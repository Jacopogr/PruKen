"""Synthetic geometry distinguishes cosine-nearest from max-min-diverse groups."""
import unittest
import numpy as np
from selection import KINDS, select_groups


class SelectionTests(unittest.TestCase):
    def test_selection(self):
        features = np.random.default_rng(4).normal(size=(576, 32))
        features /= np.linalg.norm(features, axis=1, keepdims=True)
        cosine = features @ features.T
        groups = select_groups(cosine, 34661)
        self.assertEqual(groups, select_groups(cosine, 34661))
        self.assertEqual(len(groups), 8)
        for g in groups:
            self.assertEqual(len(set(g['tokens'])), 4)
            self.assertTrue(all(0 <= i < 576 for i in g['tokens']))
        for repeat in range(2):
            rows = {g['kind']: g for g in groups if g['repeat'] == repeat}
            self.assertEqual(set(rows), set(KINDS))
            anchor = rows['similar']['anchor']
            self.assertEqual(anchor, rows['diverse']['anchor'])
            nearest = sorted((i for i in range(576) if i != anchor), key=lambda i: (-cosine[anchor, i], i))[:3]
            self.assertEqual(rows['similar']['tokens'], sorted([anchor] + nearest))
            local = rows['local_2x2']['tokens']
            self.assertEqual(local, [local[0], local[0]+1, local[0]+24, local[0]+25])
            chosen = [anchor]
            while len(chosen) < 4:
                candidate = min((i for i in range(576) if i not in chosen),
                                key=lambda i: (max(cosine[i, j] for j in chosen), i))
                chosen.append(candidate)
            self.assertEqual(rows['diverse']['tokens'], sorted(chosen))

    def test_ties(self):
        groups = select_groups(np.ones((576, 576)), 1)
        for g in groups:
            if g['kind'] in ['similar', 'diverse']:
                expected = [g['anchor']] + [i for i in range(576) if i != g['anchor']][:3]
                self.assertEqual(g['tokens'], sorted(expected))


if __name__ == '__main__':
    unittest.main()
