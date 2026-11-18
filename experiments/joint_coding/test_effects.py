from itertools import combinations
import unittest
from effects import effects,decoded_flags


class EffectsTest(unittest.TestCase):
    def table(self,f):return {s:f(s) for n in range(5) for s in combinations(range(4),n)}

    def test_additive_cancels(self):
        e=effects(self.table(lambda s:.1+sum([.02,-.01,.04,.03][i] for i in s)),range(4))
        self.assertAlmostEqual(e['excess'],0);self.assertAlmostEqual(e['four_way'],0)

    def test_pair_is_excess_not_four_way(self):
        e=effects(self.table(lambda s:.1+.2*({0,1}<=set(s))),range(4))
        self.assertAlmostEqual(e['excess'],.2);self.assertAlmostEqual(e['four_way'],0)

    def test_pure_four_way(self):
        e=effects(self.table(lambda s:.1+.2*(len(s)==4)),range(4))
        self.assertAlmostEqual(e['excess'],.2);self.assertAlmostEqual(e['four_way'],.2)
        flags=decoded_flags(self.table(lambda s:float(len(s)==4)),range(4))
        self.assertTrue(flags['decoded_complementarity']);self.assertTrue(flags['joint_beats_every_proper'])

    def test_discrete_joint_advantage_need_not_be_pure_four_way(self):
        flags=decoded_flags(self.table(lambda s:float(len(s)>=2)),range(4))
        self.assertTrue(flags['decoded_complementarity']);self.assertFalse(flags['joint_beats_every_proper'])


if __name__=='__main__':unittest.main()
