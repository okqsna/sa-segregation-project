import unittest
from collections import Counter
from random import Random

from src.board import GROUP_A, GROUP_B, create_board_1d
from src.simulation_1d import (
    FIGURE_1, FIGURE_4, clusters, find_destination, is_satisfied,
    neighbor_counts, parse, render, run,
)

# Bottom line of Schelling's Figure 2: his equilibrium for the Figure 1 line.
FIGURE_2 = "00000000+++++++++++++++0000000000+++++++++++++++0000000000000000++++++"


class LinearTests(unittest.TestCase):
    def test_parse_and_render(self):
        line = parse(FIGURE_1)
        self.assertEqual(Counter(line), {GROUP_A: 35, GROUP_B: 35})
        self.assertEqual(render(line), FIGURE_1)

    def test_neighborhood_at_the_ends(self):
        line = parse("+0+00+++0")
        self.assertEqual(neighbor_counts(line, 0), (1, 4))  # four on the inward side only
        self.assertEqual(neighbor_counts(line, 2), (3, 6))  # two outboard, four inward
        self.assertEqual(neighbor_counts(line, 4), (3, 8))

    def test_figure_1_discontents(self):
        # "Twelve stars and 14 zeros are dissatisfied" (p. 150).
        line = parse(FIGURE_1)
        unhappy = [line[i] for i in range(len(line)) if not is_satisfied(line, i)]
        self.assertEqual(Counter(unhappy), {GROUP_A: 12, GROUP_B: 14})

    def test_figure_1_first_move(self):
        # The star second from the left moves right "passing six neighbors" (p. 150).
        self.assertEqual(find_destination(parse(FIGURE_1), 1, "half", Random(0)), 7)

    def test_figure_2_is_an_equilibrium(self):
        line = parse(FIGURE_2)
        self.assertTrue(all(is_satisfied(line, i) for i in range(len(line))))
        self.assertEqual(clusters(line), [8, 15, 10, 15, 16, 6])
        self.assertEqual(run(line).moves, 0)

    def test_destination_excludes_the_mover(self):
        # The lone + would count itself if it stayed in the line while searching.
        line = parse("0+00+0000")
        self.assertIsNone(find_destination(line, 1, "half", Random(0)))

    def test_run(self):
        for rule in ["half", "third"]:
            for seed in range(5):
                with self.subTest(rule=rule, seed=seed):
                    start = create_board_1d(seed=seed)
                    result = run(start, rule, seed=seed)
                    self.assertEqual(Counter(result.line), Counter(start))
                    self.assertEqual(result, run(start, rule, seed=seed))
                    self.assertIn(result.reason, {"equilibrium", "cycle"})
                    if result.reason == "equilibrium":
                        self.assertTrue(all(
                            is_satisfied(result.line, i, rule) for i in range(len(start))
                        ))

    def test_cycle_detection(self):
        # Two stars at the end keep swapping places under the third rule.
        result = run(create_board_1d(seed=0), "third", seed=0)
        self.assertEqual(result.reason, "cycle")
        self.assertLess(result.rounds, 10)

    def test_stuck(self):
        self.assertEqual(run(parse("+0")).reason, "no_moves")

    def test_figure_4_discontents(self):
        # "All the zeros are now discontent, and three of the stars" (p. 152).
        line = parse(FIGURE_4)
        self.assertEqual(Counter(line), {GROUP_A: 35, GROUP_B: 18})
        unhappy = [line[i] for i in range(len(line)) if not is_satisfied(line, i)]
        self.assertEqual(Counter(unhappy), {GROUP_A: 3, GROUP_B: 18})

    def test_unequal_line_keeps_order(self):
        # Removing agents from the seeded start, as Schelling did with dice.
        full, reduced = create_board_1d(3), create_board_1d(3, group_a=35, group_b=18)
        self.assertEqual(Counter(reduced), {GROUP_A: 35, GROUP_B: 18})
        remaining = iter(full)
        self.assertTrue(all(cell in remaining for cell in reduced))

    def test_travel_limit_and_fallback(self):
        # The zero finds a half-zero gap only 8 steps away; within 3 steps the
        # best gap has 3 zeros among 7 neighbors, which meets a 3/8 fallback.
        line = parse("0++++000+++")
        self.assertEqual(find_destination(line, 0, "half", Random(0)), 8)
        self.assertIsNone(find_destination(line, 0, "half", Random(0), max_distance=3))
        self.assertEqual(find_destination(line, 0, "half", Random(0),
                                          max_distance=3, min_share=3 / 8), 3)

    def test_run_with_travel_limit(self):
        for limit in (5, 15):
            for fallback in (None, 3 / 8):
                with self.subTest(limit=limit, fallback=fallback):
                    start = create_board_1d(1, group_a=35, group_b=9)
                    result = run(start, "half", seed=1, max_distance=limit,
                                 fallback_share=fallback, save_history=True)
                    self.assertEqual(Counter(result.line), Counter(start))
                    self.assertLessEqual(result.distance, limit * result.moves)
                    self.assertEqual(len(result.history), result.rounds + 1)


if __name__ == "__main__":
    unittest.main()
