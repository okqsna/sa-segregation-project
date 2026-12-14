import math
import unittest

from src.board import GROUP_A, GROUP_B
from src.metrics import board_metrics, ci, group_ratios, line_metrics, summarize_metrics
from src.simulation_1d import parse

A, B = GROUP_A, GROUP_B


class BoardMetricsTests(unittest.TestCase):
    def test_small_board(self):
        # Each A sees one A and one B; the B sees two A.
        m = board_metrics([[A, A], [B, 0]], "half")
        self.assertAlmostEqual(m["same_share"], (1 / 2 + 1 / 2 + 0) / 3)
        self.assertEqual(m["homogeneous_share"], 0)
        self.assertEqual(m["isolated_share"], 0)
        self.assertAlmostEqual(m["unhappy_share"], 1 / 3)

    def test_isolated_agents(self):
        m = board_metrics([[A, 0, B]], "half")
        self.assertTrue(math.isnan(m["same_share"]))
        self.assertEqual((m["homogeneous_share"], m["isolated_share"]), (1, 1))

    def test_radius_is_used(self):
        board = [[A, 0, B, 0, 0]]
        self.assertEqual(board_metrics(board, "half", radius=1)["isolated_share"], 1)
        wide = board_metrics(board, "half", radius=2)
        self.assertEqual((wide["isolated_share"], wide["same_share"]), (0, 0))

    def test_group_ratios(self):
        # A: 1 like and 1 unlike each; B: 0 like and 2 unlike.
        self.assertEqual(group_ratios([[A, A], [B, 0]]), {"like_unlike_a": 1.0, "like_unlike_b": 0.0})
        self.assertEqual(group_ratios([[A, A, 0, B, B]])["like_unlike_b"], math.inf)


class LineMetricsTests(unittest.TestCase):
    def test_schelling_figure_2(self):
        # "440 out of 540 neighbors are of the same color" and "Thirty have no
        # neighbors of opposite color" (pp. 150-151); clusters 8, 15, 10, 15, 16, 6.
        line = parse("00000000+++++++++++++++0000000000+++++++++++++++0000000000000000++++++")
        m = line_metrics(line, "half")
        self.assertAlmostEqual(m["pooled_same_share"], 440 / 540)
        self.assertAlmostEqual(m["homogeneous_share"], 30 / 70)
        self.assertEqual((m["unhappy_share"], m["cluster_count"]), (0, 6))
        self.assertEqual(m["minority_cluster_count"], 3)  # zeros: 8, 10, 16
        self.assertAlmostEqual(m["minority_mean_cluster_size"], 34 / 3)

    def test_radius(self):
        line = [A, B, B, A]
        self.assertEqual(line_metrics(line, "half", radius=1)["homogeneous_share"], 0)
        self.assertAlmostEqual(line_metrics(line, "half", radius=3)["same_share"], 1 / 3)


class SummaryTests(unittest.TestCase):
    def test_ci(self):
        mean, error = ci([1, 2, 3])
        self.assertEqual(mean, 2)
        self.assertAlmostEqual(error, 1.96 / math.sqrt(3))

    def test_summarize_metrics(self):
        runs = [{"before": {"x": 0.0}, "after": {"x": 1.0}},
                {"before": {"x": 0.0}, "after": {"x": 3.0}}]
        row = summarize_metrics({"half": runs}).iloc[0]
        self.assertEqual((row["rule"], row["metric"]), ("half", "x"))
        self.assertEqual((row["before_mean"], row["after_mean"], row["change_mean"]), (0, 2, 2))


if __name__ == "__main__":
    unittest.main()
