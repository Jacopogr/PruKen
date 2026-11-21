import unittest
from protocol import interaction, pairs_for, positions_to_keep
class Checks(unittest.TestCase):
    def test_interactions(self):
        self.assertAlmostEqual(interaction(.1,.2,.3,.4),0)
        self.assertAlmostEqual(interaction(.1,.11,.11,.45),.33)
        self.assertLess(interaction(.1,.5,.5,.5),0) # substitutable effects
    def test_groups(self):
        p=pairs_for(34661)
        self.assertEqual(p,pairs_for(34661));self.assertEqual(len(p),16)
        self.assertEqual(len({i for x in p for i in x['tokens']}),32)
        for x in p:
            i,j=x['tokens']; d=abs(i//24-j//24)+abs(i%24-j%24)
            self.assertTrue(d==1 if x['kind']=='adjacent' else d>=12)
    def test_positions(self):
        self.assertEqual(positions_to_keep(10,2,4,[3,0]),[0,1,2,5,6,7,8,9])
        self.assertEqual(positions_to_keep(10,2,4,[]),[0,1,6,7,8,9])
        with self.assertRaises(AssertionError): positions_to_keep(10,2,4,[0,0])
if __name__=='__main__':unittest.main()
