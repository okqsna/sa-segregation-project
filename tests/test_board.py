import unittest
from collections import Counter

from src.board import (
    EMPTY, GROUP_A, GROUP_B, create_board, neighbors,
    neighbor_counts, satisfies_rule, is_satisfied,
    create_board_1d, create_board_3d, neighbors_1d, neighbors_3d,
)


class BoardTests(unittest.TestCase):
    def test_initial_line(self):
        line = create_board_1d(seed=42)
        self.assertEqual(Counter(line), {GROUP_A: 35, GROUP_B: 35})
        self.assertEqual(line, create_board_1d(seed=42))
        self.assertEqual(neighbors_1d(line, 0), [1, 2, 3, 4])
        self.assertEqual(neighbors_1d(line, 4), [0, 1, 2, 3, 5, 6, 7, 8])
        self.assertEqual(neighbors_1d(line, 69), [65, 66, 67, 68])

    def test_initial_cube(self):
        cube = create_board_3d(seed=42)
        self.assertEqual(len(cube), 6)
        self.assertTrue(all(len(layer) == 6 for layer in cube))
        self.assertTrue(all(len(row) == 6 for layer in cube for row in layer))
        self.assertEqual(Counter(cell for layer in cube for row in layer for cell in row), {
            GROUP_A: 72, GROUP_B: 72, EMPTY: 72,
        })
        self.assertEqual(cube, create_board_3d(seed=42))

    def test_cube_neighborhoods(self):
        cube = create_board_3d(seed=42)
        for position, count in [((2, 2, 2), 26), ((0, 2, 2), 17), ((0, 0, 2), 11), ((0, 0, 0), 7)]:
            with self.subTest(position=position):
                nearby = set(neighbors_3d(cube, *position))
                self.assertEqual(len(nearby), count)
                self.assertNotIn(position, nearby)
                for cell in nearby:
                    self.assertTrue(all(0 <= index < 6 for index in cell))
                    self.assertTrue(all(abs(i - j) <= 1 for i, j in zip(cell, position)))

    def test_initial_board(self):
        board = create_board(seed=42)
        self.assertEqual(len(board), 13)
        self.assertTrue(all(len(row) == 16 for row in board))
        self.assertEqual(Counter(cell for row in board for cell in row), {
            GROUP_A: 69, GROUP_B: 69, EMPTY: 70,
        })
        self.assertEqual(board, create_board(seed=42))

    def test_corner(self):
        board = [
            [1, 2, 1],
            [1, 2, 1],
            [1, 1, 1],
        ]
        self.assertEqual(set(neighbors(board, 0, 0)), {(0, 1), (1, 0), (1, 1)})
        self.assertEqual(neighbor_counts(board, 0, 0, GROUP_A), (1, 3))
        self.assertFalse(is_satisfied(board, 0, 0, "half"))
        self.assertTrue(is_satisfied(board, 0, 0, "third"))

    def test_edge(self):
        board = [
            [1, 2, 2],
            [1, 1, 1],
            [2, 2, 2],
        ]
        self.assertEqual(set(neighbors(board, 0, 1)), {
            (0, 0), (0, 2), (1, 0), (1, 1), (1, 2),
        })
        self.assertEqual(neighbor_counts(board, 0, 1, GROUP_B), (1, 5))
        self.assertFalse(is_satisfied(board, 0, 1, "half"))
        self.assertFalse(is_satisfied(board, 0, 1, "third"))

    def test_vacancies(self):
        board = [
            [0, 2, 0],
            [0, 1, 1],
            [0, 0, 0],
        ]
        self.assertEqual(len(neighbors(board, 1, 1)), 8)
        self.assertEqual(neighbor_counts(board, 1, 1, GROUP_A), (1, 2))
        self.assertTrue(is_satisfied(board, 1, 1, "half"))
        self.assertTrue(is_satisfied(board, 1, 1, "third"))
        with self.assertRaises(ValueError):
            is_satisfied(board, 0, 0, "half")

    def test_isolated_agent(self):
        board = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
        self.assertEqual(neighbor_counts(board, 1, 1, GROUP_A), (0, 0))
        self.assertTrue(is_satisfied(board, 1, 1, "half"))
        self.assertTrue(is_satisfied(board, 1, 1, "third"))

    def test_satisfaction_thresholds(self):
        for rule, required in [
            ("half", [0, 1, 1, 2, 2, 3, 3, 4, 4]),
            ("third", [0, 1, 1, 1, 1, 2, 2, 2, 2]),
            ("two", [2, 2, 2, 2, 2, 2, 2, 2, 2]),
        ]:
            for occupied, minimum in enumerate(required):
                for same in range(occupied + 1):
                    with self.subTest(rule=rule, same=same, occupied=occupied):
                        self.assertEqual(satisfies_rule(same, occupied, rule), same >= minimum)


if __name__ == "__main__":
    unittest.main()
