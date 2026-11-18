"""Minimal subset definitions under nonlinear, nonmonotone decoded scores."""
from itertools import combinations
import unittest
from analysis import all_subsets,subset_contrasts


class MinimalTest(unittest.TestCase):
    def test_pair_excess(self):
        x={():.1,(1,):.2,(2,):.25,(1,2):.6}
        r=subset_contrasts(x,(1,2))
        self.assertAlmostEqual(r['gain'],.5);self.assertAlmostEqual(r['excess'],.25)
        self.assertAlmostEqual(r['full_order'],.25)

    def test_all_subsets_include_empty(self):
        ss=all_subsets([3,1,2]);self.assertEqual(len(ss),8)
        self.assertEqual(ss[0],());self.assertEqual(ss[-1],(1,2,3))


if __name__=='__main__':unittest.main()
