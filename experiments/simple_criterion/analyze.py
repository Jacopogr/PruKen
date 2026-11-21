"""Paired K0 comparisons for a frozen cohort, using the published ablation metrics."""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'measurement_confirmation'))
from ablations import ORDER, metric_values
sys.path.insert(0, str(HERE.parents[1] / 'third_party/information-horizon/llava/eval'))
from m4c_evaluator import EvalAIAnswerProcessor

METRICS = ('first_probability', 'canonical_case_eos', 'all_variants_weighted_eos')


def analyze(run, output):
    manifest = json.loads((run / 'manifest.json').read_text())
    audit = json.loads((run / 'results/audit.json').read_text())
    assert audit['status'] == 'passed'
    records = {}
    with (run / 'results/conditions.jsonl').open() as f:
        for line in f:
            row = json.loads(line)
            tokens = tuple(row['kept_visual_tokens'])
            if row['layer'] == 0 and len(tokens) == 4:
                key = row['question_id'], tokens
                assert key not in records
                records[key] = row
    normalize = EvalAIAnswerProcessor()
    selections = []
    for e in manifest['examples']:
        groups = sorted(e['groups'], key=lambda g: (ORDER[g['kind']], g['repeat']))
        assert len(groups) == 6 and len({(g['kind'],g['repeat']) for g in groups}) == 6
        rows = [records[e['question_id'], tuple(g['tokens'])] for g in groups]
        metrics = [metric_values(r, e, normalize) for r in rows]
        choice = dict(image=e['image_id'], question=e['question_id'])
        for key in METRICS:
            winner = max(range(6), key=lambda i: metrics[i][key])
            choice[key] = rows[winner]['textvqa_score']
            choice[key + '_patches'] = str(rows[winner]['kept_visual_tokens'])
            choice[key + '_answer'] = rows[winner]['generated_text']
        selections.append(choice)
    n = len(selections)
    assert len({s['image'] for s in selections}) == n
    draws = np.random.default_rng(2026112105).integers(n, size=(10000, n))
    scores = {key: np.array([s[key] for s in selections]) for key in METRICS}
    contrasts = {}
    for label, left, right in [('primary', METRICS[1], METRICS[0]), ('secondary', METRICS[2], METRICS[1])]:
        delta = scores[left] - scores[right]
        ci = np.quantile(delta[draws].mean(axis=1), [0.025, 0.975]) * 100
        contrasts[label] = dict(left=left, right=right, difference_pp=100*delta.mean(), ci95_pp=ci.tolist(),
            better=int((delta>0).sum()), equal=int((delta==0).sum()), worse=int((delta<0).sum()),
            different_choices=sum(s[left+'_patches'] != s[right+'_patches'] for s in selections))
    result = dict(images=n, score_percent={k:100*v.mean() for k,v in scores.items()}, contrasts=contrasts)
    output.mkdir(exist_ok=True, parents=True)
    with (output/'per_image.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=selections[0].keys())
        writer.writeheader()
        writer.writerows(selections)
    (output/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('run',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    analyze(args.run, args.output)
