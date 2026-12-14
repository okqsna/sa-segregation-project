"""Parameters and histories for experiments with the existing linear model.

Movement dynamics match src.simulation_1d. No changes to shared board.py are
needed. Distance counts people passed; the focal person is removed before
candidate insertion gaps are evaluated.
"""
from dataclasses import dataclass, field
from random import Random

from src.board import GROUP_A, GROUP_B, LINE_RADIUS, satisfies_rule
from src.simulation_1d import FIGURE_1, MAX_ROUNDS, clusters, parse, render


@dataclass
class LinearResult:
    line: list[int]
    moves: int
    rounds: int
    reason: str
    distance: int = 0
    fallback_moves: int = 0
    history: list[list[int]] = field(default_factory=list)


def neighbor_counts(line, i, radius=LINE_RADIUS):
    around = line[max(0, i - radius):i] + line[i + 1:i + radius + 1]
    return around.count(line[i]), len(around)


def is_satisfied(line, i, rule="half", radius=LINE_RADIUS):
    return satisfies_rule(*neighbor_counts(line, i, radius), rule)


def find_destination(line, i, rule, rng, radius=LINE_RADIUS,
                     max_distance=None, min_share=None):
    """Choose the nearest acceptable non-original gap, breaking ties randomly.

    min_share is used only for the fallback search. Both strict and fallback
    destinations obey max_distance. Near an end, the fraction uses the actual
    number of available neighbors, excluding the mover.
    """
    group = line[i]
    others = line[:i] + line[i + 1:]
    best = []
    best_distance = None

    for gap in range(len(others) + 1):
        distance = abs(gap - i)
        if gap == i or (max_distance is not None and distance > max_distance):
            continue
        if best_distance is not None and distance > best_distance:
            continue

        around = others[max(0, gap - radius):gap] + others[gap:gap + radius]
        same, total = around.count(group), len(around)
        acceptable = (satisfies_rule(same, total, rule) if min_share is None
                      else same >= min_share * total)
        if not acceptable:
            continue
        if distance == best_distance:
            best.append(gap)
        else:
            best, best_distance = [gap], distance

    return rng.choice(best) if best else None


def run(line, rule="half", seed=None, max_rounds=MAX_ROUNDS,
        radius=LINE_RADIUS, max_distance=None, fallback_share=None,
        save_history=False, stop_on_repeat=False):
    """Run the existing left-to-right, start-of-round discontented cohort.

    A strict destination is always tried first. Fallback is considered only
    when no strict destination exists within the travel limit. Satisfaction
    and equilibrium always use the original rule. Repeated arrangements do not
    normally stop a stochastic run: the random state and individual identities
    may differ. stop_on_repeat=True reproduces the original module's 'cycle'
    stopping convention for compatibility checks.
    """
    if not isinstance(radius, int) or radius < 1:
        raise ValueError("radius must be a positive integer")
    if not isinstance(max_rounds, int) or max_rounds < 0:
        raise ValueError("max_rounds must be a nonnegative integer")
    if max_distance is not None and (not isinstance(max_distance, int) or max_distance < 0):
        raise ValueError("max_distance must be a nonnegative integer or None")
    if fallback_share is not None and not 0 <= fallback_share <= 1:
        raise ValueError("fallback_share must lie between 0 and 1")
    if any(group not in (GROUP_A, GROUP_B) for group in line):
        raise ValueError("A linear model contains only Group A and Group B; no vacancies")
    satisfies_rule(0, 0, rule)

    line = line[:]
    ids = list(range(len(line)))
    rng = Random(seed)
    moves = distance = fallback_moves = 0
    history = [line[:]] if save_history else []
    seen = set()

    def finish(rounds, reason):
        return LinearResult(line, moves, rounds, reason, distance,
                            fallback_moves, history)

    for rounds in range(max_rounds):
        turns = [ids[i] for i in range(len(line))
                 if not is_satisfied(line, i, rule, radius)]
        if not turns:
            return finish(rounds, "equilibrium")
        if stop_on_repeat and tuple(line) in seen:
            return finish(rounds, "cycle")
        seen.add(tuple(line))

        round_moves = 0
        for person in turns:
            i = ids.index(person)
            if is_satisfied(line, i, rule, radius):
                continue
            gap = find_destination(line, i, rule, rng, radius, max_distance)
            used_fallback = False
            if gap is None and fallback_share is not None:
                gap = find_destination(line, i, rule, rng, radius,
                                       max_distance, fallback_share)
                used_fallback = gap is not None
            if gap is None:
                continue

            group = line.pop(i)
            ids.pop(i)
            line.insert(gap, group)
            ids.insert(gap, person)
            round_moves += 1
            distance += abs(gap - i)
            fallback_moves += int(used_fallback)

        moves += round_moves
        if save_history:
            history.append(line[:])
        if round_moves == 0:
            return finish(rounds + 1, "no_moves")

    unhappy = any(not is_satisfied(line, i, rule, radius) for i in range(len(line)))
    return finish(max_rounds, "max_rounds" if unhappy else "equilibrium")
