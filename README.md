# sa-segregation-project

Schelling's segregation model with 1D, 2D and 3D starting fields and a 2D simulation.

Python 3.10+; no external dependencies.

```bash
python -m src.simulation --seed 42 --rule half   # print a before-and-after board
python -m unittest -v                            # run all tests
```

## Board and agent rules

`src/board.py` also generates the following starting fields. Each generator accepts a seed for reproducibility.

| Field | Generator | Starting population | Neighborhood |
|---|---|---|---|
| 1D line | `create_board_1d(seed=42)` | 35 A and 35 B | Up to four neighbors on each side, as in Schelling's Figure 1 |
| 3D cube | `create_board_3d(seed=42)` | 72 A, 72 B and 72 vacancies in a 6 × 6 × 6 cube | Up to 26 adjacent cells, including diagonals |

The cube extends the 2D neighborhood by one axis. Its population keeps the two groups equal and about one third of the cells vacant, close to the existing 2D setup. Use `neighbors_1d(line, index)` or `neighbors_3d(cube, layer, row, col)` to inspect the bounded neighborhoods. The 3D helper returns cell coordinates, including vacant cells.

`src/board.py` initializes a random 13 × 16 board with 69 agents from each group and 70 vacancies. It implements bounded Moore neighborhoods, occupied-neighbor counts and both satisfaction rules (`half` and `third`).

```python
from src.board import EMPTY, create_board, is_satisfied

board = create_board(seed=42)
if board[0][0] != EMPTY:
    print(is_satisfied(board, 0, 0, "half"))
```

## Movement and simulation

`src/simulation.py` moves discontented agents in row-major rounds to the nearest satisfactory vacancy (Manhattan distance), breaking ties with a seeded random choice. `run()` returns the final board, the move and round counts, and the stopping reason (`equilibrium`, `no_moves` or `max_rounds`).

```python
from src.board import create_board
from src.simulation import run

result = run(create_board(seed=42), "half", seed=42)
print(result.moves, result.rounds, result.reason)
```

See [Model setup and presentation](docs/model.md) for the paper background and rule definitions, and [Simulation method](docs/simulation.md) for the movement rules.
