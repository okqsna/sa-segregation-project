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


def create_board_1d(seed: int | None = None,
                   group_a: int = LINE_AGENTS_PER_GROUP,
                   group_b: int = LINE_AGENTS_PER_GROUP) -> Board1D:
    """Create a line; unequal counts delete agents from the same seeded start."""
    if group_a < 0 or group_b < 0:
        raise ValueError("Group counts must be nonnegative")

    count = max(group_a, group_b)
    cells = _shuffled_cells(count, 0, seed)
    rng = Random(None if seed is None else 1000 + seed)
    removed = set()
    for group, keep in [(GROUP_A, group_a), (GROUP_B, group_b)]:
        positions = [i for i, cell in enumerate(cells) if cell == group]
        if keep < count:
            rng.shuffle(positions)
        removed.update(positions[:count - keep])
    return [cell for i, cell in enumerate(cells) if i not in removed]


def create_board(seed: int | None = None,
                 group_a: int = AGENTS_PER_GROUP,
                 group_b: int = AGENTS_PER_GROUP) -> Board:
    vacancies = ROWS * COLS - group_a - group_b

    if group_a < 0 or group_b < 0 or vacancies < 0:
        raise ValueError("Group counts must be nonnegative and fit on the board")

    cells = [GROUP_A] * group_a + [GROUP_B] * group_b + [EMPTY] * vacancies
    Random(seed).shuffle(cells)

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


def neighbors_1d(board: Board1D, index: int, radius: int = LINE_RADIUS) -> list[int]:
    """Return up to radius neighbors on each side of an agent."""
    return [
        i
        for i in range(max(0, index - radius), min(len(board), index + radius + 1))
        if i != index
    ]


def neighbors(board: Board, row: int, col: int, radius: int = 1):
    return [(r, c) for r in range(max(0, row - radius), min(len(board), row + radius + 1))
            for c in range(max(0, col - radius), min(len(board[0]), col + radius + 1))
            if (r, c) != (row, col)]


def neighbor_counts(board: Board, row: int, col: int, group: int, radius: int = 1):
    cells = [board[r][c] for r, c in neighbors(board, row, col, radius)]
    return cells.count(group), len(cells) - cells.count(EMPTY)

def is_satisfied( board: Board, row: int, col: int, rule: str, radius: int = 1):
    group = board[row][col]

    if group == EMPTY:
        raise ValueError("Cell is vacant")

    if rule == "third" and radius != 1:
        raise ValueError("The discrete third rule is defined only for radius=1")

    same, occupied = neighbor_counts(board, row, col, group, radius)
    return satisfies_rule(same, occupied, rule)


def neighbors_3d(board: Board3D, layer: int, row: int, col: int) -> list[tuple[int, int, int]]:
    """Return the surrounding cells in a bounded 3 × 3 × 3 neighborhood."""
    return [
        (z, r, c)
        for z in range(max(0, layer - 1), min(len(board), layer + 2))
        for r, c in neighbors(board[z], row, col) + [(row, col)]
        if (z, r, c) != (layer, row, col)
    ]


def satisfies_rule(same: int, occupied: int, rule: str) -> bool:
    if rule == "half":
        return 2 * same >= occupied
    if rule == "third":
        # Schelling's discrete approximation, rather than an exact 1/3 threshold.
        return occupied == 0 or same >= (1 if occupied <= 4 else 2)
    if rule == "two":
        # Figure 13: "a minimum of two neighbors of like color" (p. 160), an
        # absolute count, so agents with fewer than two neighbors never qualify.
        return same >= 2
    raise ValueError(f"Unknown satisfaction rule: {rule}")

