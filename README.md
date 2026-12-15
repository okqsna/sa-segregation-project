# Schelling Segregation Models

Replication of three models from Thomas Schelling’s *Dynamic Models of Segregation* (1971). We examine how individual neighborhood preferences can produce collective segregation and compare our simulations with the paper.

## Models

- **Linear:** agents move along a line to the nearest position that satisfies their neighborhood requirement.
- **Spatial 2D:** agents occupy a grid and move to the nearest acceptable vacant cell.
- **Bounded neighborhood:** individuals enter or leave one shared neighborhood according to its composition and their tolerance.

## Experiments

| Notebook in `experiments/` | What we test |
|---|---|
| `01-spatial-2d-neighborhood.ipynb` | Neighbor requirements, unequal group sizes, update order and neighborhood size |
| `02-linear-neighborhood.ipynb` | Cluster formation, neighborhood size, unequal groups and movement restrictions |
| `03-bounded-neighborhood-paper.ipynb` | Tolerance, available populations, initial composition and responses to disturbances |

The linear and 2D experiments use 30 random seeds. The bounded-neighborhood experiments are deterministic.

## Main findings

The simulations reproduce the paper’s central mechanism: requirements that allow mixed neighborhoods can still produce substantial segregation.

Most tested tendencies agree with the paper. Differences remain in minority clustering and convergence under movement restrictions. Exact numerical replication is limited by incompletely specified movement details and comparisons between our averages and the author’s individual examples.

## Getting started

Requires Python 3.13+ and uv.

```bash
uv sync
uv run python -m src.simulation_1d
uv run python -m src.simulation --seed 42 --rule half
uv run python -m unittest -v
```

Run the notebooks in `experiments/` to explore the experiments and plots.

## Documentation

- [Model definitions](docs/model.md)
- [Simulation rules and implementation choices](docs/simulation.md)
- [Original paper](https://www.suz.uzh.ch/dam/jcr:00000000-68cb-72db-ffff-ffffff8071db/04.02_schelling_71.pdf)

Schelling, T. C. (1971). *Dynamic Models of Segregation*. Journal of Mathematical Sociology, 1(2), 143–186.