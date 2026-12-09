# sa-segregation-project

Replication of Schelling's two-dimensional segregation model.

Python 3.10+; no external dependencies.

```bash
python -m src.simulation --seed 42 --rule half   # print a before-and-after board
python -m unittest -v                            # run all tests
```

## Board and agent rules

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
