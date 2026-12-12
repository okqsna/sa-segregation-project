"""Simulation of Schelling's linear model (1971, pp. 149-153).

People stand in a line with no vacancies (``create_board_1d``). Each looks at
the four nearest people on either side, fewer near the ends of the line
(``neighbors_1d``). A discontented person moves to the nearest gap between two
others where the rule would be met and squeezes in there; distance is the
number of people passed on the way.
"""
import argparse
from dataclasses import dataclass
from random import Random

from src.board import (
    GROUP_A, GROUP_B, LINE_RADIUS, Board1D, create_board_1d, neighbors_1d, satisfies_rule,
)

MAX_ROUNDS = 100
SYMBOLS = {GROUP_A: "+", GROUP_B: "0"}

# Figure 1: odd and even digits from a column of random numbers (p. 149).
FIGURE_1 = "0+000++0+00++00+++0++0++00++00++00++0+0+00+++0++00000+++000+00++0+0++0"


@dataclass
class LinearResult:
    line: Board1D
    moves: int
    rounds: int
    reason: str  # "equilibrium", "no_moves", "cycle" or "max_rounds"


def parse(text: str) -> Board1D:
    groups = {symbol: group for group, symbol in SYMBOLS.items()}
    return [groups[symbol] for symbol in text]


def render(line: Board1D) -> str:
    return "".join(SYMBOLS[group] for group in line)


def neighbor_counts(line: Board1D, i: int) -> tuple[int, int]:
    """Count same-group and total neighbors of the person at ``i``."""
    around = [line[j] for j in neighbors_1d(line, i)]
    return around.count(line[i]), len(around)


def is_satisfied(line: Board1D, i: int, rule: str = "half") -> bool:
    return satisfies_rule(*neighbor_counts(line, i), rule)


def find_destination(line: Board1D, i: int, rule: str, rng: Random) -> int | None:
    """Return the nearest satisfactory gap for the person at ``i``.

    Gaps are numbered in the line without that person: gap ``g`` lies between
    ``others[g - 1]`` and ``others[g]``, and gap ``i`` is where the person
    already stands. Ties are broken with ``rng``; ``None`` means no gap works.
    """
    group = line[i]
    others = line[:i] + line[i + 1:]
    best: list[int] = []
    best_distance = None
    for g in range(len(others) + 1):
        distance = abs(g - i)
        if g == i or (best_distance is not None and distance > best_distance):
            continue
        around = others[max(0, g - LINE_RADIUS):g] + others[g:g + LINE_RADIUS]
        if not satisfies_rule(around.count(group), len(around), rule):
            continue
        if distance == best_distance:
            best.append(g)
        else:
            best, best_distance = [g], distance
    return rng.choice(best) if best else None


def run(
    line: Board1D, rule: str = "half", seed: int | None = None, max_rounds: int = MAX_ROUNDS,
) -> LinearResult:
    """Move discontented people until equilibrium, a stalled round, a cycle or ``max_rounds``.

    Following Schelling, a round gives a turn to everyone discontented at its
    start, from left to right. Anyone content when the turn comes stays, and
    anyone who becomes discontent during the round waits for the next round.
    A cycle is detected when a round starts from an arrangement of groups seen
    before. The input line is not modified.
    """
    line = line[:]
    ids = list(range(len(line)))
    rng = Random(seed)
    moves = 0
    seen: set[tuple[int, ...]] = set()
    for rounds in range(max_rounds):
        turns = [ids[i] for i in range(len(line)) if not is_satisfied(line, i, rule)]
        if not turns:
            return LinearResult(line, moves, rounds, "equilibrium")
        if tuple(line) in seen:
            return LinearResult(line, moves, rounds, "cycle")
        seen.add(tuple(line))
        round_moves = 0
        for person in turns:
            i = ids.index(person)
            if is_satisfied(line, i, rule):
                continue
            g = find_destination(line, i, rule, rng)
            if g is None:
                continue
            group = line.pop(i)
            ids.pop(i)
            line.insert(g, group)
            ids.insert(g, person)
            round_moves += 1
        moves += round_moves
        if round_moves == 0:
            return LinearResult(line, moves, rounds + 1, "no_moves")
    unsatisfied = any(not is_satisfied(line, i, rule) for i in range(len(line)))
    return LinearResult(line, moves, max_rounds, "max_rounds" if unsatisfied else "equilibrium")


def clusters(line: Board1D) -> list[int]:
    """Lengths of the runs of consecutive people from the same group."""
    sizes: list[int] = []
    for i, group in enumerate(line):
        if i > 0 and group == line[i - 1]:
            sizes[-1] += 1
        else:
            sizes.append(1)
    return sizes


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Schelling's linear model.")
    parser.add_argument("--seed", type=int, default=None,
                        help="random starting line (default: Schelling's Figure 1)")
    parser.add_argument("--rule", choices=["half", "third"], default="half")
    args = parser.parse_args()

    before = parse(FIGURE_1) if args.seed is None else create_board_1d(seed=args.seed)
    result = run(before, args.rule, seed=args.seed or 0)
    unhappy = {i for i in range(len(before)) if not is_satisfied(before, i, args.rule)}
    print(f"Before ({len(unhappy)} discontented, marked ^):")
    print(render(before))
    print("".join("^" if i in unhappy else " " for i in range(len(before))))
    print("After:")
    print(render(result.line))
    print(f"clusters={clusters(result.line)} moves={result.moves} "
          f"rounds={result.rounds} reason={result.reason}")


if __name__ == "__main__":
    main()
