import unittest
from collections import Counter

from src.board import (
    EMPTY, GROUP_A, GROUP_B, create_board, neighbors,
    neighbor_counts, satisfies_rule, is_satisfied,
)


class BoardTests(unittest.TestCase):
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
        self.assertFalse(is_satisfied(board, 0, 0, "half"))
        self.assertFalse(is_satisfied(board, 0, 0, "third"))

    def test_isolated_agent(self):
        board = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
        self.assertEqual(neighbor_counts(board, 1, 1, GROUP_A), (0, 0))
        self.assertTrue(is_satisfied(board, 1, 1, "half"))
        self.assertTrue(is_satisfied(board, 1, 1, "third"))

    def test_satisfaction_thresholds(self):
        for rule, required in [
            ("half", [0, 1, 1, 2, 2, 3, 3, 4, 4]),
            ("third", [0, 1, 1, 1, 1, 2, 2, 2, 2]),
        ]:
            for occupied, minimum in enumerate(required):
                for same in range(occupied + 1):
                    with self.subTest(rule=rule, same=same, occupied=occupied):
                        self.assertEqual(satisfies_rule(same, occupied, rule), same >= minimum)


if __name__ == "__main__":
    unittest.main()
