import io
import itertools
import unittest
from threshold import choose, read_scores


class Tests(unittest.TestCase):
    def test_unequal_costs(self):
        rows = [(0.9, 1), (0.8, 0), (0.7, 1)]
        self.assertEqual(choose(rows, 1, 4), (0.7, 1, 0, 1))
        self.assertEqual(choose(rows, 4, 1), (0.9, 0, 1, 1))

    def test_equal_scores_move_together(self):
        self.assertEqual(choose([(1, 1), (1, 0)], 1, 1), (None, 0, 1, 1))

    def test_zero_cutoff(self):
        self.assertEqual(choose([(0, 1)], 1, 1), (0, 0, 0, 0))

    def test_invalid_costs(self):
        for costs in [(0, 0), (-1, 3), (3, -1)]:
            with self.assertRaises(ValueError):
                choose([(1, 1)], *costs)

    def test_csv_errors(self):
        for body in ["", "NaN,0", "1.01,0", "-1,1", "0.2,y", "x,0", "1,0,0"]:
            with self.subTest(body=body), self.assertRaises(ValueError):
                choose(read_scores(io.StringIO("score,label\n" + body)), 1, 2)

    def test_precise_scores(self):
        stream = io.StringIO("score,label\n0.50000000000000001,1\n0.5,0")
        self.assertEqual(choose(read_scores(stream), 1, 1).cost, 0)

    def test_against_exhaustive_search(self):
        for labels in itertools.product([0, 1], repeat=4):
            rows = list(zip([0, 0.5, 1, 0.5], labels))
            for a, b in [(1, 1), (4, 1), (1, 4), (0, 1), (1, 0)]:
                costs = [sum(a if y == 0 else b for x, y in rows if (x >= t) != y)
                         for t in [2, 1, 0.5, 0]]
                self.assertEqual(choose(rows, a, b).cost, min(costs))
