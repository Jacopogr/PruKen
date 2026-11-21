"""Check exact pruning when a larger group's score can fall after a smaller group improves."""
import unittest

from run_replica import family, search_k0, subsets


class TestSubsetSearch(unittest.TestCase):
    def test_nonmonotone_scores_and_overlapping_candidates(self):
        entry = {'groups': [list(range(8)), list(range(3, 11))]}
        sets = family(entry)
        scores = {(0,): .3, (3, 4, 5): .6, (7, 8, 9, 10): 1.}
        # Even an improving superset of a losing pair containing 0 cannot be minimal.
        scores[(0, 1, 2)] = 1.
        rows, found = search_k0(sets, lambda ws: dict(windows=ws, score=scores.get(ws, 0.)), 1.)
        expected = sorted(ws for ws in sets if len(ws) >= 3 and scores.get(ws, 0.) > 0
                          and all(scores.get(t, 0.) == 0 for t in subsets(ws) if t != ws))
        self.assertEqual(found, expected)
        self.assertEqual(found, [(3, 4, 5), (7, 8, 9, 10)])
        self.assertEqual(len(rows), len({r['windows'] for r in rows}))
        self.assertLess(len(rows), len(sets))

    def test_annotation_ceiling_can_be_below_one(self):
        rows, targets = search_k0([(), (1,), (2,), (1, 2)], lambda ws: dict(windows=ws, score=.6), .6)
        self.assertEqual([r['windows'] for r in rows], [()])
        self.assertEqual(targets, [])


if __name__ == '__main__':
    unittest.main()
