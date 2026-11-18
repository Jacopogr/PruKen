import math
import unittest
from protocol import sequence_scores,coalitions


class Checks(unittest.TestCase):
    def test_log_probability_preserves_tiny_ratios(self):
        a=sequence_scores([math.log(1e-100)]*4,[1,2,3,4])
        b=sequence_scores([math.log(1e-100)]*3+[math.log(2e-100)],[1,2,3,4])
        self.assertAlmostEqual(b['reference_log_probability']-a['reference_log_probability'],math.log(2))

    def test_boundary_is_retained_in_primary_and_excluded_only_in_secondary(self):
        s=sequence_scores([math.log(.5),math.log(.1)],[29871,10])
        self.assertAlmostEqual(s['first_probability'],.5)
        self.assertAlmostEqual(s['teacher_forced_mean_probability'],.3)
        self.assertAlmostEqual(s['mean_nonboundary_log_probability'],math.log(.1))

    def test_all_subsets_shared_empty(self):
        groups=[dict(tokens=[1,2,3,4]),dict(tokens=[5,6,7,8])]
        self.assertEqual(len(coalitions(groups)),32)
        self.assertEqual(len(coalitions(groups+groups)),32)


if __name__=='__main__':unittest.main()
