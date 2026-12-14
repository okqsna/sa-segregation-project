# sa-segregation-project

Replication of Schelling's (1971) dynamic models of segregation: the linear (1D) model, the checkerboard (2D) model and the bounded-neighborhood model.

Python 3.13+. The simulations use only the standard library; the experiment notebooks need numpy, pandas, matplotlib and ipykernel, listed in `pyproject.toml`.

```bash
uv sync                                            # install the dependencies
python -m src.simulation_1d                        # Schelling's Figure 1 line, before and after
python -m src.simulation --seed 42 --rule half     # 2D board, before and after
python -m unittest -v                              # run all tests
```

## Board and agent rules

`src/board.py` initializes a random 13 × 16 board with 69 agents from each group and 70 vacancies. It implements bounded Moore neighborhoods of any radius, occupied-neighbor counts and both satisfaction rules (`half` and `third`). The discrete `third` rule is defined only for radius 1.

```python
from src.board import EMPTY, create_board, is_satisfied

board = create_board(seed=42)
if board[0][0] != EMPTY:
    print(is_satisfied(board, 0, 0, "half"))
```

`src/board.py` also generates the following starting fields. Each generator accepts a seed for reproducibility.

| Field | Generator | Starting population | Neighborhood |
|---|---|---|---|
| 1D line | `create_board_1d(seed=42)` | 35 A and 35 B; smaller groups are removed from the same seeded line | Up to four neighbors on each side, as in Schelling's Figure 1 |
| 3D cube | `create_board_3d(seed=42)` | 72 A, 72 B and 72 vacancies in a 6 × 6 × 6 cube | Up to 26 adjacent cells, including diagonals |

There is currently no simulation for the 3D cube.

## Movement and simulation

`src/simulation.py` moves discontented agents in rounds to the nearest satisfactory vacancy (Manhattan distance), breaking ties with a seeded random choice. Rounds run in row-major order or, with `order="center_out"`, from the centre outwards. `run()` returns the final board, the move and round counts, and the stopping reason (`equilibrium`, `no_moves`, `cycle` or `max_rounds`).

```python
from src.board import create_board
from src.simulation import run

result = run(create_board(seed=42), "half", seed=42)
print(result.moves, result.rounds, result.reason)
```

| Model | Module | Movement |
|---|---|---|
| 1D line | `src/simulation_1d.py` | Squeeze in at the nearest satisfactory gap between two people; optional travel limit and fallback share |
| 2D board | `src/simulation.py` | Nearest satisfactory vacancy; optional neighborhood radius and update order |
| Bounded neighborhood | `src/simulation_bounded.py` | The least tolerant resident leaves or the most tolerant outsider enters, one person at a time |

## Experiments

The notebooks in `experiments/` run each model under the conditions Schelling describes and compare the results with the paper. `src/metrics.py`, `src/metrics_bounded.py`, `src/plots.py` and `src/plots_bounded.py` hold the shared measures and plots.

| Notebook | Paper |
|---|---|
| `01-spatial-2d-neighborhood.ipynb` | Checkerboard model, pp. 154–165 |
| `02-linear-neighborhood.ipynb` | Linear model, pp. 149–154 |
| `03-bounded-neighborhood-paper.ipynb` | Bounded-neighborhood model, pp. 167–173 |

## Documentation

- [Model setup and presentation](docs/model.md): paper background and rule definitions (part 1)
- [Simulation method](docs/simulation.md): movement rules and the choices made translating the hand simulation (part 2)
