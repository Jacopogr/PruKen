"""CPU regression checks for geometry, the cached design and paired summaries."""
import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

from analyze import effects, extract, summarize
from design import FULL, LAYERS, candidates, contrasts, neighbors, patches, retained
from prepare import ROOT

sys.path.insert(0,str(ROOT/'experiments/measurement_validity'))
from protocol import retained_conditions


class WindowTests(unittest.TestCase):
    def test_window_grid(self):
        self.assertEqual(patches([0]),(0,1,24,25))
        self.assertEqual(patches([78]),(300,301,324,325))
        self.assertEqual(patches([143]),(550,551,574,575))
        self.assertEqual(patches(range(144)),FULL)
        with self.assertRaises(ValueError):
            patches([2,2])

    def test_matched_controls_and_no_wrap(self):
        for qid in range(50):
            design=candidates(qid)
            self.assertEqual(design,candidates(qid))
            for index,order in enumerate(design['orders']):
                self.assertEqual(len(set(order)),8)
                self.assertIn(design['adjacent'][index],neighbors(order[0]))
                self.assertFalse(set(design['context']) & set(order+[design['adjacent'][index]]))
            self.assertEqual(len(list(contrasts(design,0))),10)
            self.assertEqual(len(list(contrasts(design,1))),8)
        self.assertNotIn(12,neighbors(11))

    def test_runner_receives_correct_sets_at_each_boundary(self):
        d=candidates(10)
        e=dict(retained_sets=retained(d,1),context_retained_sets=retained(d,0))
        for layer in LAYERS:
            sets=retained_conditions(e,dict(context_layers=[0,4,8]),[],layer)
            self.assertEqual(sets,retained(d,layer))
            for _,_,c,g in contrasts(d,layer):
                self.assertIn(patches([*c,*g]),sets)
        self.assertEqual(retained_conditions(e,{},[]),e['retained_sets'])

    def test_additive_and_positive_pair(self):
        d=candidates(1)
        table={k:np.full(3,len(k)/576) for k in retained(d,0)}
        for _,_,c,g in contrasts(d,0):
            gain,single,j=effects(table,c,g)
            np.testing.assert_allclose(gain,single.sum(axis=0),atol=1e-12)
            np.testing.assert_allclose(j,0,atol=1e-12)
        c=d['context']
        g=d['orders'][0][:2]
        table[patches(c+g)]+=.05
        np.testing.assert_allclose(effects(table,c,g)[2],.05)

    def test_complete_synthetic_report(self):
        rows=[]
        for i in range(5):
            d=candidates(i)
            m=dict(profile='main',examples=[dict(window_design=d,image_id=str(i),question_id=i)],layers=LAYERS)
            tables={(str(i),l):{k:(len(k)/576,)*3 for k in retained(d,l)} for l in LAYERS}
            rows.extend(extract(m,tables))
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            summarize(rows,out)
            result=json.loads((out/'summary.json').read_text())
            self.assertIsNone(result['earliest_supported_boundary'])
            self.assertEqual(result['images'],5)
            with (out/'simultaneous_band.csv').open() as f:
                self.assertEqual([int(r['layer']) for r in csv.DictReader(f)],list(LAYERS))
            self.assertGreater((out/'size_depth.pdf').stat().st_size,1000)


if __name__=='__main__':
    unittest.main()
