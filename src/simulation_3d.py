"""Schelling's checkerboard model generalized to any number of dimensions.

Used for the 3D cube from ``src.board.create_board_3d``; convert with
``from_nested`` and ``to_nested``.

Cells are addressed by coordinate tuples. A cell's neighborhood is every cell
within one step along each axis (8 in 2D, 26 in 3D, fewer on the boundary),
and movement follows the same rules as ``src.simulation``: rounds in
row-major order, nearest satisfactory vacancy by Manhattan distance, and
seeded tie-breaking. With the ``half`` rule on a 2D grid this reproduces
``src.simulation`` exactly.

Schelling's discrete "third" thresholds are only defined for up to eight
neighbors, so here ``third`` means an exact share: ``3 * same >= occupied``.
"""
import argparse
from dataclasses import dataclass
from itertools import product
from random import Random

from src.board import EMPTY, GROUP_A, GROUP_B, create_board_3d

MAX_ROUNDS = 100

Pos = tuple[int, ...]
Shape = tuple[int, ...]


@dataclass
class Grid:
    shape: Shape
    cells: dict[Pos, int]

    def copy(self) -> "Grid":
        return Grid(self.shape, dict(self.cells))


@dataclass
class GridResult:
    grid: Grid
    moves: int
    rounds: int
    reason: str  # "equilibrium", "no_moves", "cycle" or "max_rounds"


RULES = {
    "half": lambda same, occupied: 2 * same >= occupied,
    "third": lambda same, occupied: 3 * same >= occupied,
}


def positions(shape: Shape) -> list[Pos]:
    """All coordinates in row-major order (last axis fastest)."""
    return list(product(*(range(size) for size in shape)))


def from_nested(board) -> Grid:
    """Build a grid from nested lists, such as ``create_board`` or ``create_board_3d``."""
    shape = []
    level = board
    while isinstance(level, list):
        shape.append(len(level))
        level = level[0]

    def cell(pos: Pos) -> int:
        value = board
        for index in pos:
            value = value[index]
        return value

    return Grid(tuple(shape), {p: cell(p) for p in positions(tuple(shape))})


def to_nested(grid: Grid):
    """Inverse of ``from_nested``."""
    def build(prefix: Pos):
        if len(prefix) == len(grid.shape):
            return grid.cells[prefix]
        return [build(prefix + (i,)) for i in range(grid.shape[len(prefix)])]
    return build(())


def neighbors(shape: Shape, pos: Pos) -> list[Pos]:
    """Cells within one step on every axis, without wrapping around."""
    ranges = [range(max(0, x - 1), min(size, x + 2)) for x, size in zip(pos, shape)]
    return [p for p in product(*ranges) if p != pos]


def neighbor_counts(grid: Grid, pos: Pos, group: int) -> tuple[int, int]:
    cells = [grid.cells[p] for p in neighbors(grid.shape, pos)]
    return cells.count(group), len(cells) - cells.count(EMPTY)


def is_satisfied(grid: Grid, pos: Pos, rule: str) -> bool:
    group = grid.cells[pos]
    if group == EMPTY:
        raise ValueError(f"Cell {pos} is vacant, not an agent")
    return RULES[rule](*neighbor_counts(grid, pos, group))


def agents(grid: Grid) -> list[Pos]:
    return [p for p in positions(grid.shape) if grid.cells[p] != EMPTY]


def discontented(grid: Grid, rule: str) -> list[Pos]:
    return [p for p in agents(grid) if not is_satisfied(grid, p, rule)]


def find_destination(grid: Grid, pos: Pos, rule: str, rng: Random) -> Pos | None:
    """Nearest satisfactory vacancy by Manhattan distance; see ``src.simulation``."""
    group = grid.cells[pos]
    grid.cells[pos] = EMPTY
    try:
        best: list[Pos] = []
        best_distance = None
        for p in positions(grid.shape):
            if grid.cells[p] != EMPTY or p == pos:
                continue
            distance = sum(abs(a - b) for a, b in zip(p, pos))
            if best_distance is not None and distance > best_distance:
                continue
            if not RULES[rule](*neighbor_counts(grid, p, group)):
                continue
            if distance == best_distance:
                best.append(p)
            else:
                best, best_distance = [p], distance
    finally:
        grid.cells[pos] = group
    return rng.choice(best) if best else None


def run(
    grid: Grid, rule: str, seed: int | None = None, max_rounds: int = MAX_ROUNDS,
) -> GridResult:
    """Same round structure and stopping reasons as ``src.simulation.run``."""
    grid = grid.copy()
    rng = Random(seed)
    moves = 0
    seen: set[tuple[int, ...]] = set()
    for rounds in range(max_rounds):
        if not discontented(grid, rule):
            return GridResult(grid, moves, rounds, "equilibrium")
        state = tuple(grid.cells[p] for p in positions(grid.shape))
        if state in seen:
            return GridResult(grid, moves, rounds, "cycle")
        seen.add(state)
        arrived: set[Pos] = set()
        round_moves = 0
        for pos in agents(grid):
            if pos in arrived or is_satisfied(grid, pos, rule):
                continue
            destination = find_destination(grid, pos, rule, rng)
            if destination is None:
                continue
            grid.cells[destination], grid.cells[pos] = grid.cells[pos], EMPTY
            arrived.add(destination)
            round_moves += 1
        moves += round_moves
        if round_moves == 0:
            return GridResult(grid, moves, rounds + 1, "no_moves")
    reason = "max_rounds" if discontented(grid, rule) else "equilibrium"
    return GridResult(grid, moves, max_rounds, reason)


def render(grid: Grid) -> str:
    """Draw a 3D grid layer by layer (first axis), with the 2D symbols."""
    symbols = {EMPTY: ".", GROUP_A: "#", GROUP_B: "O"}
    if len(grid.shape) != 3:
        raise ValueError("render() draws 3D grids only")
    layers, rows, cols = grid.shape
    return "\n\n".join(
        f"layer {z}\n" + "\n".join(
            " ".join(symbols[grid.cells[(z, r, c)]] for c in range(cols))
            for r in range(rows)
        )
        for z in range(layers)
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one 3D Schelling simulation.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--rule", choices=sorted(RULES), default="half")
    args = parser.parse_args()

    before = from_nested(create_board_3d(seed=args.seed))
    result = run(before, args.rule, seed=args.seed)
    print(f"Before ({len(discontented(before, args.rule))} discontented):")
    print(render(before))
    print(f"\nAfter ({len(discontented(result.grid, args.rule))} discontented):")
    print(render(result.grid))
    print(f"\nmoves={result.moves} rounds={result.rounds} reason={result.reason}")


if __name__ == "__main__":
    main()
