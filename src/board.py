from random import Random

ROWS = 13
COLS = 16
EMPTY = 0
GROUP_A = 1
GROUP_B = 2
AGENTS_PER_GROUP = 69
VACANCIES = 70
LINE_AGENTS_PER_GROUP = 35
LINE_RADIUS = 4
CUBE_SIDE = 6

Board1D = list[int]
Board = list[list[int]]
Board3D = list[Board]


def _shuffled_cells(agents_per_group: int, vacancies: int, seed: int | None) -> list[int]:
    cells = (
        [GROUP_A] * agents_per_group
        + [GROUP_B] * agents_per_group
        + [EMPTY] * vacancies
    )
    Random(seed).shuffle(cells)
    return cells


def create_board_1d(seed: int | None = None) -> Board1D:
    """Shuffle 35 agents per group into Schelling's fully occupied line."""
    return _shuffled_cells(LINE_AGENTS_PER_GROUP, 0, seed)


def create_board(seed: int | None = None) -> Board:
    cells = _shuffled_cells(AGENTS_PER_GROUP, VACANCIES, seed)
    return [cells[i:i + COLS] for i in range(0, ROWS * COLS, COLS)]


def create_board_3d(seed: int | None = None) -> Board3D:
    """Build a 6 × 6 × 6 board with one third of cells vacant."""
    layer_size = CUBE_SIDE ** 2
    cells_per_type = CUBE_SIDE ** 3 // 3
    cells = _shuffled_cells(cells_per_type, cells_per_type, seed)
    return [
        [cells[start:start + CUBE_SIDE]
         for start in range(layer, layer + layer_size, CUBE_SIDE)]
        for layer in range(0, len(cells), layer_size)
    ]


def neighbors_1d(board: Board1D, index: int) -> list[int]:
    """Return up to four neighbors on each side of an agent."""
    return [
        i
        for i in range(max(0, index - LINE_RADIUS), min(len(board), index + LINE_RADIUS + 1))
        if i != index
    ]


def neighbors(board: Board, row: int, col: int) -> list[tuple[int, int]]:
    """Return the surrounding cells without wrapping around the board."""
    return [
        (r, c)
        for r in range(max(0, row - 1), min(len(board), row + 2))
        for c in range(max(0, col - 1), min(len(board[0]), col + 2))
        if (r, c) != (row, col)
    ]


def neighbors_3d(board: Board3D, layer: int, row: int, col: int) -> list[tuple[int, int, int]]:
    """Return the surrounding cells in a bounded 3 × 3 × 3 neighborhood."""
    return [
        (z, r, c)
        for z in range(max(0, layer - 1), min(len(board), layer + 2))
        for r, c in neighbors(board[z], row, col) + [(row, col)]
        if (z, r, c) != (layer, row, col)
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
