# Motivation and model setup

## Motivation

Schelling (1971) investigates how individual preferences can produce collective patterns of residential segregation. Even agents who accept mixed neighborhoods may collectively create highly segregated regions. The research question is: **How does the minimum desired number of same-group neighbors affect the segregation that emerges from local decisions?**

## Model

- A bounded 13 × 16 board contains 208 cells: 69 agents of group A, 69 of group B and 70 vacancies, randomly assigned.
- Each agent occupies one cell and observes the surrounding eight cells (Moore neighborhood). Edge cells have five neighbors and corner cells have three; there is no wrapping.
- Only occupied neighboring cells count. The center cell and vacancies are excluded.
- Let `s` be the number of same-group neighbors and `n` the total number of occupied neighbors.

| Rule | Condition for satisfaction |
|---|---|
| Half | `2 * s >= n` |
| Approximately one third | At least one same-group neighbor if `1 <= n <= 4`; at least two if `5 <= n <= 8` |

The second rule follows Schelling's discrete thresholds for Figure 11 (p. 159), not an exact mathematical one-third threshold. An isolated agent (`n = 0`) is treated as satisfied under both rules as a simulation convention. Vacant cells are not agents.

### Hand-worked verification

| Case | Same-group | Occupied | Half | Third |
|---|---:|---:|---|---|
| Corner with one A and two B neighbors, focal A | 1 | 3 | No | Yes |
| Edge with one B and four A neighbors, focal B | 1 | 5 | No | No |
| Interior with one A, one B and six vacancies, focal A | 1 | 2 | Yes | Yes |
| Isolated agent | 0 | 0 | Yes | Yes |

These cases and all possible occupied-neighbor counts are covered in `tests/test_board.py`.

## Presentation (approximately 1:30)

Our project is based on Thomas Schelling's 1971 paper on dynamic models of segregation. The main idea is that segregation can emerge from individual decisions even when agents do not explicitly want to live in completely homogeneous neighborhoods. We investigate how changing the minimum preference for same-group neighbors influences the collective outcome.

We represent the area as a grid of thirteen rows and sixteen columns. There are two equally sized groups with sixty-nine agents each and seventy vacant cells. At the start, the agents and vacancies are randomly distributed across the board.

Each agent evaluates the eight surrounding cells, including diagonal neighbors. Because the board has fixed boundaries, a corner has only three neighbors and an edge has five. Vacant cells do not count when evaluating preferences.

We compare two satisfaction rules. Under the first, at least half of an agent's occupied neighbors must belong to its own group. Under the second, an agent requires one similar neighbor when it has up to four occupied neighbors, and two when it has five to eight. We treat agents with no neighbors as satisfied. These rules let us compare the effects of stricter and more tolerant local preferences.

## Reference

Schelling, T. C. (1971). [Dynamic Models of Segregation](https://www.suz.uzh.ch/dam/jcr%3A00000000-68cb-72db-ffff-ffffff8071db/04.02_schelling_71.pdf). *Journal of Mathematical Sociology*, 1(2), 143–186. See pp. 154–159.
