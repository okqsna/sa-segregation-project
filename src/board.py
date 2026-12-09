from random import Random

ROWS = 13
COLS = 16
EMPTY = 0
GROUP_A = 1
GROUP_B = 2
AGENTS_PER_GROUP = 69
VACANCIES = 70

Board = list[list[int]]


def create_board(seed: int | None = None) -> Board:
    cells = (
        [GROUP_A] * AGENTS_PER_GROUP
        + [GROUP_B] * AGENTS_PER_GROUP
        + [EMPTY] * VACANCIES
    )
    Random(seed).shuffle(cells)
    return [cells[i:i + COLS] for i in range(0, ROWS * COLS, COLS)]


def neighbors(board: Board, row: int, col: int) -> list[tuple[int, int]]:
    """Return the surrounding cells without wrapping around the board."""
    return [
        (r, c)
        for r in range(max(0, row - 1), min(len(board), row + 2))
        for c in range(max(0, col - 1), min(len(board[0]), col + 2))
        if (r, c) != (row, col)
    ]


def neighbor_counts(board: Board, row: int, col: int, group: int) -> tuple[int, int]:
    """Count same-group and occupied neighbors for group A or B."""
    cells = [board[r][c] for r, c in neighbors(board, row, col)]
    return cells.count(group), len(cells) - cells.count(EMPTY)


def satisfies_rule(same: int, occupied: int, rule: str) -> bool:
    if rule == "half":
        return 2 * same >= occupied
    if rule == "third":
        # Schelling's discrete approximation, rather than an exact 1/3 threshold.
        return occupied == 0 or same >= (1 if occupied <= 4 else 2)
    raise ValueError(f"Unknown satisfaction rule: {rule}")


def is_satisfied(board: Board, row: int, col: int, rule: str) -> bool:
    group = board[row][col]
    if group == EMPTY:
        raise ValueError(f"Cell ({row}, {col}) is vacant, not an agent")
    same, occupied = neighbor_counts(board, row, col, group)
    return satisfies_rule(same, occupied, rule)
