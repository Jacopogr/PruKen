import unittest
from protocol import subsets,decompose,groups_for,without_ocr
T=dict(singleton_abs=.01,joint_gain=.05,interaction=.02)
class Checks(unittest.TestCase):
 def test_additive(self):
    g=(0,1,2,3);v={s:.1+.02*len(s) for s in subsets(g)};d=decompose(g,v,T)
    self.assertAlmostEqual(d['additive_excess'],0);self.assertAlmostEqual(d['pure_four_way'],0)
 def test_pure_quartet(self):
    g=(0,1,2,3);v={s:.5 if len(s)==4 else .1 for s in subsets(g)};d=decompose(g,v,T)
    self.assertAlmostEqual(d['pure_four_way'],.4);self.assertTrue(d['low_all_proper_high_joint'])
 def test_pair_not_four_way(self):
    g=(0,1,2,3);v={s:.1+(.4 if 0 in s and 1 in s else 0) for s in subsets(g)};d=decompose(g,v,T)
    self.assertAlmostEqual(d['pure_four_way'],0);self.assertTrue(d['low_singletons_high_joint']);self.assertFalse(d['low_all_proper_high_joint'])
 def test_geometry(self):
    gs=groups_for(34661);self.assertEqual(gs,groups_for(34661));self.assertEqual(len(gs),8)
    self.assertEqual(len({i for g in gs for i in g['tokens']}),32)
    for g in gs:
     self.assertEqual(len(subsets(g['tokens'])),16)
     if g['kind']=='local_2x2':
      i,j,k,l=g['tokens'];self.assertEqual([j-i,k-i,l-i],[1,24,25])
     else:
      import itertools
      self.assertTrue(all(abs(i//24-j//24)+abs(i%24-j%24)>=12 for i,j in itertools.combinations(g['tokens'],2)))
 def test_no_ocr(self):
    self.assertEqual(without_ocr('Question?\nReference OCR token: secret\nAnswer the question using a single word or phrase.'),'Question?\nAnswer the question using a single word or phrase.')
    with self.assertRaises(AssertionError):without_ocr('Unexpected prompt')
if __name__=='__main__':unittest.main()
