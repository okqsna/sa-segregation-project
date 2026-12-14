import unittest
from collections import Counter
from random import Random

from src.board import EMPTY, GROUP_A, GROUP_B, create_board, is_satisfied
from src.simulation import agents, find_destination, run

A, B = GROUP_A, GROUP_B


def counts(board):
    return Counter(cell for row in board for cell in row)


class FindDestinationTests(unittest.TestCase):
    def test_old_cell_is_not_counted_as_neighbor(self):
        # Counting A's old cell would make (0, 1) look satisfactory (1 of 2).
        board = [
            [A, 0, 0, 0],
            [B, 0, 0, 0],
            [0, 0, 0, 0],
        ]
        self.assertEqual(find_destination(board, 0, 0, "half", Random(0)), (0, 2))
        self.assertEqual(board[0][0], A)

    def test_nearest_by_manhattan_distance(self):
        board = [
            [B, B, 0, 0, 0],
            [B, A, B, 0, 0],
            [B, B, B, 0, A],
        ]
        # (1, 3) is closer but has two B neighbors and one A; (0, 4) also
        # satisfies but is farther than (1, 4), which sits next to the other A.
        self.assertEqual(find_destination(board, 1, 1, "half", Random(0)), (1, 4))

    def test_ties_are_seeded(self):
        board = [
            [0, 0, 0, 0, 0],
            [0, 0, B, 0, 0],
            [0, B, A, B, 0],
            [0, 0, B, 0, 0],
            [0, 0, 0, 0, 0],
        ]
        found = {find_destination(board, 2, 2, "half", Random(seed)) for seed in range(50)}
        self.assertGreater(len(found), 1)
        # Every nearer vacancy touches a B; the four corners tie at distance 4.
        self.assertTrue(found <= {(0, 0), (0, 4), (4, 0), (4, 4)})
        self.assertEqual(
            find_destination(board, 2, 2, "half", Random(7)),
            find_destination(board, 2, 2, "half", Random(7)),
        )

    def test_no_satisfactory_vacancy(self):
        board = [[A, B, 0, B]]
        self.assertIsNone(find_destination(board, 0, 0, "half", Random(0)))


class RunTests(unittest.TestCase):
    def test_single_move_reaches_equilibrium(self):
        board = [
            [A, 0, 0, 0],
            [B, 0, 0, 0],
            [0, 0, 0, 0],
        ]
        result = run(board, "half")
        self.assertEqual(result.board, [
            [0, 0, A, 0],
            [B, 0, 0, 0],
            [0, 0, 0, 0],
        ])
        self.assertEqual((result.moves, result.rounds, result.reason), (1, 1, "equilibrium"))
        self.assertEqual(board[0][0], A)

    def test_stuck_without_vacancies(self):
        result = run([[A, B]], "half")
        self.assertEqual((result.moves, result.reason), (0, "no_moves"))

    def test_round_limit(self):
        result = run([[A, B, 0]], "half", max_rounds=0)
        self.assertEqual((result.moves, result.rounds, result.reason), (0, 0, "max_rounds"))

    def test_full_board(self):
        for rule in ["half", "third"]:
            for seed in range(5):
                with self.subTest(rule=rule, seed=seed):
                    start = create_board(seed)
                    result = run(start, rule, seed=seed)
                    self.assertEqual(counts(result.board), counts(start))
                    self.assertEqual(result, run(start, rule, seed=seed))
                    if result.reason == "equilibrium":
                        self.assertTrue(all(
                            is_satisfied(result.board, r, c, rule)
                            for r, c in agents(result.board)
                        ))

    def test_update_order(self):
        board = [[A, B, A], [B, A, B], [A, B, A]]
        self.assertEqual(agents(board)[0], (0, 0))
        self.assertEqual(agents(board, "center_out")[0], (1, 1))
        self.assertEqual(sorted(agents(board, "center_out")), sorted(agents(board)))
        with self.assertRaises(ValueError):
            agents(board, "centre_out")

    def test_history(self):
        result = run(create_board(0), "half", seed=0, save_history=True)
        self.assertEqual(len(result.history), result.rounds + 1)
        self.assertEqual(result.history[0], create_board(0))
        self.assertEqual(result.history[-1], result.board)

    def test_larger_radius(self):
        for seed in range(3):
            with self.subTest(seed=seed):
                start = create_board(seed)
                result = run(start, "half", seed=seed, radius=2)
                self.assertEqual(counts(result.board), counts(start))
                self.assertEqual(result.reason, "equilibrium")
                self.assertTrue(all(
                    is_satisfied(result.board, r, c, "half", radius=2)
                    for r, c in agents(result.board)
                ))


if __name__ == "__main__":
    unittest.main()
