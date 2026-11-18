"""Check disjoint EOS events and official-weighted finite-set aggregation."""
import math
import unittest
from variants import summarize


class VariantsTest(unittest.TestCase):
    def test_prefixes_become_disjoint_with_eos(self):
        # Textual prefixes overlap; EOS-terminated token events do not.
        rows=[dict(token_ids=[7,2],logps=[math.log(.5),math.log(.4)],textvqa_weight=1.),
              dict(token_ids=[7,8,2],logps=[math.log(.5),math.log(.3),math.log(.2)],textvqa_weight=.3)]
        result=summarize(rows)
        self.assertAlmostEqual(math.exp(result['variant_log_mass']),.23)
        self.assertAlmostEqual(math.exp(result['variant_log_weighted_mass']),.209)

    def test_tiny_probabilities_remain_comparable(self):
        rows=[dict(token_ids=[i,2],logps=[-1000.,-10.],textvqa_weight=1.) for i in [7,8]]
        self.assertAlmostEqual(summarize(rows)['variant_log_mass'],-1010+math.log(2))

    def test_duplicate_paths_rejected(self):
        row=dict(token_ids=[7,2],logps=[-.5,-.3],textvqa_weight=1.)
        with self.assertRaises(AssertionError):summarize([row,row])


if __name__=='__main__':unittest.main()
