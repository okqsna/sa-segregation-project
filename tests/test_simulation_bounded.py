import unittest

import numpy as np

from src.simulation_bounded import choose_move, create_population, run


class PopulationTests(unittest.TestCase):
    def test_straight_line_schedule(self):
        population = create_population(100, 50, 2, 5)
        self.assertEqual((len(population["W"]), len(population["B"])), (100, 50))
        self.assertTrue(np.all(np.diff(population["W"]) < 0))  # most tolerant first
        self.assertAlmostEqual(population["W"][0], 2 * (1 - 0.5 / 100))
        self.assertAlmostEqual(np.median(population["W"]), 1.0)  # median white: ratio 1 (p. 168)

    def test_invalid_population(self):
        with self.assertRaises(ValueError):
            create_population(0, 100)
        with self.assertRaises(ValueError):
            create_population(100, 100, tolerance_w=0)


class MoveTests(unittest.TestCase):
    def test_nobody_enters_an_all_other_area(self):
        tolerances = create_population(100, 100, 5, 5)["W"]
        self.assertEqual(choose_move(0, 100, tolerances), 0)
        self.assertEqual(choose_move(0, 0, tolerances), 1)

    def test_least_tolerant_resident_leaves(self):
        tolerances = np.array([2.0, 1.0, 0.5])
        self.assertEqual(choose_move(3, 3, tolerances), -1)  # ratio 1 > 0.5
        self.assertEqual(choose_move(2, 2, tolerances), 0)   # ratio 1 fits; 1 > 0.5 for the next
        self.assertEqual(choose_move(1, 1, tolerances), 1)   # ratio 1 <= 1 for the next outsider


class RunTests(unittest.TestCase):
    def final(self, tolerance, group_b, initial):
        result = run(create_population(100, group_b, tolerance, tolerance), initial)
        return tuple(int(x) for x in result["history"][-1]), result["reason"]

    def test_figure_19_mixed_equilibrium(self):
        # "a stable mixture at 80 blacks and 80 whites" (p. 171).
        self.assertEqual(self.final(5, 100, (50, 50)), ((80, 80), "equilibrium"))
        self.assertEqual(self.final(5, 100, (81, 79)), ((80, 80), "equilibrium"))

    def test_figure_19_pure_states_persist(self):
        self.assertEqual(self.final(5, 100, (100, 0)), ((100, 0), "equilibrium"))
        self.assertEqual(self.final(5, 100, (0, 100)), ((0, 100), "equilibrium"))

    def test_figure_20_unequal_numbers(self):
        self.assertEqual(self.final(5, 50, (50, 50)), ((100, 0), "equilibrium"))

    def test_figure_21_no_stable_mixture(self):
        self.assertEqual(self.final(2, 100, (51, 49)), ((100, 0), "equilibrium"))
        self.assertEqual(self.final(2, 100, (49, 51)), ((0, 100), "equilibrium"))

    def test_invalid_arguments(self):
        population = create_population()
        for kwargs in [{"order": "random"}, {"max_rounds": 0}, {"initial": (101, 0)}]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                run(population, **kwargs)


if __name__ == "__main__":
    unittest.main()
