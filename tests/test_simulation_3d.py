import unittest
from collections import Counter
from random import Random

from src import simulation, simulation_3d
from src.board import EMPTY, GROUP_A, GROUP_B, create_board, create_board_3d, neighbors_3d

A, B = GROUP_A, GROUP_B


class GridTests(unittest.TestCase):
    def test_nested_conversion(self):
        cube = create_board_3d(seed=1)
        g = simulation_3d.from_nested(cube)
        self.assertEqual(g.shape, (6, 6, 6))
        self.assertEqual(Counter(g.cells.values()), {A: 72, B: 72, EMPTY: 72})
        self.assertEqual(g.cells[(1, 2, 3)], cube[1][2][3])
        self.assertEqual(simulation_3d.to_nested(g), cube)

    def test_neighbors_match_board_3d(self):
        cube = create_board_3d(seed=1)
        for pos in simulation_3d.positions((6, 6, 6)):
            self.assertEqual(set(simulation_3d.neighbors((6, 6, 6), pos)), set(neighbors_3d(cube, *pos)))

    def test_neighbors_3d(self):
        shape = (3, 3, 3)
        self.assertEqual(len(simulation_3d.neighbors(shape, (0, 0, 0))), 7)   # corner
        self.assertEqual(len(simulation_3d.neighbors(shape, (0, 0, 1))), 11)  # edge
        self.assertEqual(len(simulation_3d.neighbors(shape, (0, 1, 1))), 17)  # face
        self.assertEqual(len(simulation_3d.neighbors(shape, (1, 1, 1))), 26)  # interior

    def test_neighbors_1d(self):
        self.assertEqual(simulation_3d.neighbors((5,), (0,)), [(1,)])
        self.assertEqual(simulation_3d.neighbors((5,), (2,)), [(1,), (3,)])

    def test_rules(self):
        g = simulation_3d.from_nested([[A, A], [B, B]])  # every agent: 1 like of 3
        self.assertFalse(simulation_3d.is_satisfied(g, (0, 0), "half"))
        self.assertTrue(simulation_3d.is_satisfied(g, (0, 0), "third"))
        g = simulation_3d.from_nested([[A, B], [B, B]])  # the A: 0 like of 3
        self.assertFalse(simulation_3d.is_satisfied(g, (0, 0), "third"))
        with self.assertRaises(ValueError):
            simulation_3d.is_satisfied(simulation_3d.Grid((1, 1), {(0, 0): EMPTY}), (0, 0), "half")

    def test_matches_2d_simulation(self):
        for seed in range(5):
            with self.subTest(seed=seed):
                board = create_board(seed)
                expected = simulation.run(board, "half", seed=seed)
                result = simulation_3d.run(simulation_3d.from_nested(board), "half", seed=seed)
                self.assertEqual(result.grid, simulation_3d.from_nested(expected.board))
                self.assertEqual((result.moves, result.rounds, result.reason),
                                 (expected.moves, expected.rounds, expected.reason))

    def test_destination_excludes_the_mover(self):
        g = simulation_3d.from_nested([[A, 0, 0, 0], [B, 0, 0, 0], [0, 0, 0, 0]])
        self.assertEqual(simulation_3d.find_destination(g, (0, 0), "half", Random(0)), (0, 2))

    def test_run_3d(self):
        for rule in ["half", "third"]:
            for seed in range(3):
                with self.subTest(rule=rule, seed=seed):
                    start = simulation_3d.from_nested(create_board_3d(seed))
                    result = simulation_3d.run(start, rule, seed=seed)
                    self.assertEqual(Counter(result.grid.cells.values()),
                                     Counter(start.cells.values()))
                    self.assertEqual(result.reason, "equilibrium")
                    self.assertEqual(simulation_3d.discontented(result.grid, rule), [])
                    self.assertNotEqual(start, result.grid)


if __name__ == "__main__":
    unittest.main()
