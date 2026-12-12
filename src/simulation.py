import argparse
from dataclasses import dataclass
from random import Random

from src.board import (
    EMPTY, GROUP_A, GROUP_B, Board, create_board, is_satisfied,
    neighbor_counts, satisfies_rule,
)

MAX_ROUNDS = 100


@dataclass
class SimulationResult:
    board: Board
    moves: int
    rounds: int
    reason: str  # "equilibrium", "no_moves", "cycle" or "max_rounds"


def agents(board: Board) -> list[tuple[int, int]]:
    """Agent positions in row-major order, starting from the upper-left corner."""
    return [
        (r, c)
        for r, row in enumerate(board)
        for c, cell in enumerate(row)
        if cell != EMPTY
    ]


def discontented(board: Board, rule: str) -> list[tuple[int, int]]:
    return [(r, c) for r, c in agents(board) if not is_satisfied(board, r, c, rule)]


def find_destination(
    board: Board, row: int, col: int, rule: str, rng: Random,
) -> tuple[int, int] | None:
    """Return the nearest vacancy (Manhattan distance) that satisfies the agent.

    The agent's own cell is treated as vacant while candidates are checked,
    so the agent never counts itself as a neighbor of its destination.
    Ties are broken with ``rng``; ``None`` means no vacancy is satisfactory.
    """
    group = board[row][col]
    board[row][col] = EMPTY
    try:
        best: list[tuple[int, int]] = []
        best_distance = None
        for r, line in enumerate(board):
            for c, cell in enumerate(line):
                if cell != EMPTY or (r, c) == (row, col):
                    continue
                distance = abs(r - row) + abs(c - col)
                if best_distance is not None and distance > best_distance:
                    continue
                if not satisfies_rule(*neighbor_counts(board, r, c, group), rule):
                    continue
                if distance == best_distance:
                    best.append((r, c))
                else:
                    best, best_distance = [(r, c)], distance
    finally:
        board[row][col] = group
    return rng.choice(best) if best else None


def run(
    board: Board, rule: str, seed: int | None = None, max_rounds: int = MAX_ROUNDS,
) -> SimulationResult:
    """Move discontented agents until equilibrium, a stalled round, a cycle or ``max_rounds``.

    Each round scans the agents present at its start in row-major order. An
    agent still discontented when its turn comes moves at once, so later agents
    see the updated board. Agents that arrived earlier in the same round are not
    moved again until the next round. A cycle is detected when a round starts
    from a board seen before. The input board is not modified.
    """
    board = [row[:] for row in board]
    rng = Random(seed)
    moves = 0
    seen: set[tuple[tuple[int, ...], ...]] = set()
    for rounds in range(max_rounds):
        if not discontented(board, rule):
            return SimulationResult(board, moves, rounds, "equilibrium")
        state = tuple(map(tuple, board))
        if state in seen:
            return SimulationResult(board, moves, rounds, "cycle")
        seen.add(state)
        arrived: set[tuple[int, int]] = set()
        round_moves = 0
        for row, col in agents(board):
            if (row, col) in arrived or is_satisfied(board, row, col, rule):
                continue
            destination = find_destination(board, row, col, rule, rng)
            if destination is None:
                continue
            r, c = destination
            board[r][c], board[row][col] = board[row][col], EMPTY
            arrived.add(destination)
            round_moves += 1
        moves += round_moves
        if round_moves == 0:
            return SimulationResult(board, moves, rounds + 1, "no_moves")
    reason = "max_rounds" if discontented(board, rule) else "equilibrium"
    return SimulationResult(board, moves, max_rounds, reason)


def render(board: Board) -> str:
    """Draw the board with Schelling's symbols: # and O for agents, . for vacancies."""
    symbols = {EMPTY: ".", GROUP_A: "#", GROUP_B: "O"}
    return "\n".join(" ".join(symbols[cell] for cell in row) for row in board)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one Schelling simulation.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--rule", choices=["half", "third"], default="half")
    args = parser.parse_args()

    before = create_board(args.seed)
    result = run(before, args.rule, seed=args.seed)
    print(f"Before ({len(discontented(before, args.rule))} discontented):")
    print(render(before))
    print(f"\nAfter ({len(discontented(result.board, args.rule))} discontented):")
    print(render(result.board))
    print(f"\nmoves={result.moves} rounds={result.rounds} reason={result.reason}")


if __name__ == "__main__":
    main()
