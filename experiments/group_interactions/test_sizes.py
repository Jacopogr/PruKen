import unittest
from itertools import combinations
from analyze_sizes import subset_metrics
class SizeChecks(unittest.TestCase):
 def values(self,fn):return {s:(fn(s),fn(s)*2) for n in range(5) for s in combinations(range(4),n)}
 def test_all_subsets_used(self):
  r=subset_metrics(range(4),self.values(lambda s:.1+.02*len(s)))
  self.assertEqual([x['subset_count'] for x in r],[4,6,4,1])
  for x in r:
   self.assertAlmostEqual(x['gain'],.02*x['size']);self.assertAlmostEqual(x['excess'],0)
   if x['size']>1:self.assertAlmostEqual(x['pure'],0)
 def test_pure_quartet(self):
  r=subset_metrics(range(4),self.values(lambda s:.5 if len(s)==4 else .1))
  for x in r[:3]:self.assertAlmostEqual(x['gain'],0)
  self.assertAlmostEqual(r[3]['pure'],.4);self.assertAlmostEqual(r[3]['excess'],.4)
 def test_pair_not_higher_order(self):
  r=subset_metrics(range(4),self.values(lambda s:.1+(.4 if 0 in s and 1 in s else 0)))
  self.assertAlmostEqual(r[1]['gain'],.4/6);self.assertAlmostEqual(r[2]['gain'],.2)
  self.assertAlmostEqual(r[3]['excess'],.4);self.assertAlmostEqual(r[3]['pure'],0)
if __name__=='__main__':unittest.main()
