# sa-segregation-project

Replication of Schelling's two-dimensional segregation model.

## Board and agent rules

`src/board.py` initializes a random 13 × 16 board with 69 agents from each group and 70 vacancies. It implements bounded Moore neighborhoods, occupied-neighbor counts and both satisfaction rules (`half` and `third`).

Python 3.10+; no external dependencies.

```bash
python3 -m unittest discover -s tests -v
```

Example:

```python
from src.board import EMPTY, create_board, is_satisfied

board = create_board(seed=42)
if board[0][0] != EMPTY:
    print(is_satisfied(board, 0, 0, "half"))
```

See [Model setup and presentation](docs/model.md) for the paper background and rule definitions.
