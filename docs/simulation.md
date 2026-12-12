# Simulation method

## Movement rule

Schelling (1971, p. 155) moves each discontented agent "to the nearest satisfactory square, with 'nearest' measured by the number of squares one traverses horizontally and vertically". `src/simulation.py` implements this as follows:

1. **Rounds.** A round scans the agents present at its start in row-major order, beginning in the upper-left corner. This matches the order Schelling used for Figure 8 ("working generally from the upper left corner downward and to the right").
2. **Sequential updates.** An agent that is still discontented when its turn comes moves at once, so agents later in the scan see the updated board. An agent that became content because of earlier moves stays put. An agent that has already moved into a cell during the current round is not moved again until the next round.
3. **Destination.** The agent moves to the nearest vacancy (Manhattan distance) where it would be satisfied. Its old cell is treated as vacant while candidates are evaluated, so the agent never counts itself as a neighbor of its destination.
4. **Ties.** If several satisfactory vacancies are equally near, one is chosen with a seeded random generator, so every run is reproducible.
5. **No destination.** If no vacancy satisfies the agent, it stays where it is.
6. **Stopping.** The simulation stops with one of four reasons:
   - `equilibrium`: every agent is satisfied;
   - `no_moves`: some agents are discontented but none of them can move;
   - `cycle`: a round starts from a board that has already occurred, so the process would repeat forever;
   - `max_rounds`: 100 rounds have passed (a final safeguard).

The result contains the final board, the number of moves, the number of rounds and the stopping reason. The starting board is not modified, and moves only swap an agent with a vacancy, so group sizes are preserved.

## Translating the hand simulation into code

Schelling moved coins by hand and notes that "no exact rule for the order of moves has been adhered to strictly" (p. 155). The code has to fix the choices he left open:

| Question | Schelling | Our choice |
|---|---|---|
| Order of moves | Roughly upper-left to lower-right (Fig. 8) or centre outwards (Fig. 9) | Row-major from the upper-left, repeated in rounds |
| Equally near vacancies | Not specified | Seeded random choice |
| Nobody can satisfy an agent | "There is no guarantee" (p. 156) | The agent stays; the run stops if no one can move |
| End of the process | Continue "until the entire board is in equilibrium" | Equilibrium, a round without moves, a repeated board, or 100 rounds |

On the 30 seeded boards (seeds 0–29), every run reached equilibrium: within 2–5 rounds and 44–72 moves under the half rule, and within 3 rounds and 10–26 moves under the third rule.

## 1D line and 3D cube

The same method runs on the other two starting fields from `src/board.py`.

**1D line (`src/simulation_1d.py`).** This follows Schelling's linear model (pp. 149–153), which has no vacancies:

- Each of the 70 people looks at the four nearest people on either side (`neighbors_1d`).
- A discontented person moves to the nearest *gap between two people* where the rule would be met, and squeezes in there. Distance is the number of people passed on the way.
- As in the paper, a round gives a turn, from left to right, to everyone who was discontented when the round began. Anyone content by the time their turn comes stays; anyone who becomes discontent waits for the next round.
- `python -m src.simulation_1d` runs Schelling's own Figure 1 line. It reproduces his count of 12 stars and 14 zeros discontented at the start, and his first move (the star second from the left passes six people).

**3D cube (`src/simulation_3d.py`).** This is a general n-dimensional version of the 2D code, applied to the 6 × 6 × 6 cube from `create_board_3d`:

- Each agent looks at up to 26 surrounding cells, and moves to the nearest satisfactory vacancy by Manhattan distance in three axes.
- Schelling's discrete "third" thresholds are defined only for up to eight neighbors, so in 3D `third` means an exact share: at least one third of occupied neighbors.
- On a 2D board this module gives exactly the same result as `src/simulation.py`, which the tests check.
- `python -m src.simulation_3d --seed 42 --rule half` prints the cube layer by layer before and after.

**Cycles.** In 1D, a run can end in a `cycle`. Near an end of the line, two people from the same group can keep swapping places: each move makes the other one discontented. Schelling's rules do not exclude this, and it leaves only one to three people discontented. Cycles occurred in 10 of 30 random lines under the half rule and 13 under the third rule. They never occurred on the 2D board or in the 3D cube.

## Example

`python -m src.simulation --seed 42 --rule half` (`#` and `O` are the two groups, `.` is a vacancy):

```
Before (44 discontented)              After (0 discontented)
# O . O . O O . . O # O # # # O       # # # O . O O O # . # . # # # .
# # . # O O . # # . # # # . # #       # # O . O O O . # . # # # . # #
. O # O O . O # O . # # # . # .       . O . O O . O O # # # # # # . .
O O O O . O # . . # O # O O O .       O O O O . O . . . # . # . . O O
O O . # . O O . O . . # # . . O       O O . . . O O . O O # # # O O O
# . O # . O # . O O O . . # O .       O O . . . O . . O O O # # . O .
O . # O O . . O # . O # . O # O       # # O O O . . O . . O . # # . O
# . O O . O . . . . O O # # . O       # # . O . O . . . . O # # # O O
. # # # # O O # O O . . # . . O       # # # # . O O . O O O . # . . O
# . # # . O O . # O # O O # # .       . # # # # O O . . O . O . # # O
O O # O . . O . # . O . # # O .       O O # . # . O # # . O O # # . .
O # O . . . # . . . O # # # # #       O . O # . . # . # # O O # # # #
O . # . . . # . # # # O . # # .       O . . O . . # . # # . . # # # .
```

43 moves over 2 rounds, stopping at equilibrium.

## Presentation (approximately 1:30)

Schelling ran his model by hand, moving coins on a sheet of paper. To turn it into a program, we had to make precise the rules he left open.

The simulation works in rounds. In each round we go through the agents from the upper-left corner, row by row, just as Schelling did for one of his figures. When an unhappy agent's turn comes, it moves immediately to the nearest vacant cell where it would be satisfied. Distance is counted in horizontal and vertical steps. If two cells are equally close, a seeded random choice decides, so every run can be repeated exactly. If no cell would satisfy the agent, it stays.

One subtle point: when an agent checks a possible new home, its old cell counts as empty. Otherwise the agent would count itself as a neighbor.

The simulation stops when everyone is satisfied, when no unhappy agent can move, or after a hundred rounds.

Here is one board before and after, under the half rule. At the start, 44 agents are unhappy and the groups are mixed. After 43 moves in only two rounds, everyone is satisfied, and the board has split into clearly separated regions.
