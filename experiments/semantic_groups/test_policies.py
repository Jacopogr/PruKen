import unittest
import numpy as np
from policies import word_patches, spread, question_groups, select_words


class Policies(unittest.TestCase):
    def test_square_mapping(self):
        b=dict(top_left_x=0,top_left_y=0,width=2/24,height=2/24)
        self.assertEqual(word_patches(b,336,336),[0,1,24,25])
        self.assertEqual(spread([0,1,24,25]),[0,1,24,25])

    def test_pad_mapping(self):
        b=dict(top_left_x=0,top_left_y=0,width=1,height=1)
        p=word_patches(b,336,168)
        self.assertEqual(min(p),6*24);self.assertEqual(max(p),18*24-1)
        self.assertEqual(len(p),288)

    def test_question_ranking(self):
        g=question_groups(np.arange(576),np.eye(576))
        self.assertEqual(g[0]['tokens'],[572,573,574,575])
        self.assertEqual(g[2]['tokens'],[568,569,570,571])
        self.assertFalse(set(g[1]['tokens'])&set(g[3]['tokens']))
        self.assertTrue(all(i>=512 for r in g if r['kind']=='question_diverse' for i in r['tokens']))

    def test_duplicate_word_boxes_not_two_groups(self):
        b=dict(top_left_x=0,top_left_y=0,width=2/24,height=2/24)
        self.assertEqual(select_words([dict(word='a',bounding_box=b)]*2,336,336,1),[])


if __name__=='__main__':unittest.main()
