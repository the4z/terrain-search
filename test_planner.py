import unittest

import numpy as np
from planner import search, terrain, trial


class PlannerTests(unittest.TestCase):
    def test_weighted_detour(self):
        route = search([[1, 8, 1], [1, 1, 1]], (0, 0), (0, 2))
        self.assertEqual(route.cost, 4)
        self.assertNotIn((0, 1), route.cells)

    def test_disconnected(self):
        self.assertFalse(search([[1, 0, 1]], (0, 0), (0, 2)).cells)

    def test_identity(self):
        self.assertEqual(search([[4]], (0, 0), (0, 0)).cost, 0)

    def test_bad_cost(self):
        for v in (-1, 0.1, np.nan, np.inf):
            with self.assertRaises(ValueError):
                search([[1, v]], (0, 0), (0, 1))

    def test_path_integrity(self):
        for seed in range(12):
            m, s, g = terrain(seed, 0.18, 23)
            for w in (0, 1, 1.5, 2.5):
                r = search(m, s, g, w)
                if r.cells:
                    self.assertEqual((r.cells[0], r.cells[-1]), (s, g))
                    self.assertTrue(all(m[p] > 0 for p in r.cells))
                    self.assertTrue(
                        all(
                            abs(a - c) + abs(b - d) == 1
                            for (a, b), (c, d) in zip(r.cells, r.cells[1:])
                        )
                    )
                    self.assertEqual(sum(m[p] for p in r.cells[1:]), r.cost)

    def test_cost_oracle(self):
        for i in range(8):
            self.assertEqual(len(list(trial(i, 0.24))), 4)

    def test_empty_grid(self):
        m = np.ones((15, 12))
        self.assertEqual(search(m, (0, 0), (14, 11)).cost, 25)
