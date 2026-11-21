"""Verify exact OCR/no-OCR pairing and bootstrap within-image metric differences."""
import argparse
from collections import defaultdict
import hashlib
from itertools import zip_longest
import json
from pathlib import Path

import numpy as np

KINDS = ['uniform', 'local_2x2', 'similar', 'diverse']
METRICS = ['joint_gain', 'additive_excess', 'abs_four_way']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('noocr', type=Path)
    parser.add_argument('ocr', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    runs = [args.noocr, args.ocr]
    cfg = [json.loads((r/'results/config.json').read_text()) for r in runs]
    assert cfg[0]['ocr'] is False and cfg[1]['ocr'] is True
    for key in ['models', 'layers', 'group_size', 'precision', 'position_policy', 'versions', 'thresholds']:
        assert cfg[0][key] == cfg[1][key], key
    manifests = [json.loads((r/'manifest.json').read_text()) for r in runs]
    assert len(manifests[0]['examples']) == len(manifests[1]['examples']) == 200
    for a, b in zip(manifests[0]['examples'], manifests[1]['examples']):
        assert {k:v for k,v in a.items() if k!='prompt'} == {k:v for k,v in b.items() if k!='prompt'}
        assert b['prompt'] == b['source_prompt_with_ocr']
    for r in runs:
        assert json.loads((r/'results/audit.json').read_text())['status'] == 'passed'
    bases = [defaultdict(dict), defaultdict(dict)]
    rows = [[], []]
    count = 0
    ocr_seconds = 0.; ocr_peak = 0
    with (runs[0]/'results/conditions.jsonl').open() as fa, (runs[1]/'results/conditions.jsonl').open() as fb:
        for la, lb in zip_longest(fa, fb):
            assert la is not None and lb is not None
            pair = [json.loads(la), json.loads(lb)]
            ocr_seconds += pair[1]['seconds']
            ocr_peak = max(ocr_peak, pair[1]['peak_allocated_bytes'])
            for key in ['question_id', 'image_id', 'layer', 'kept_visual_tokens', 'target_answer',
                        'target_token_id', 'target_token_ids', 'visual_offset']:
                assert pair[0][key] == pair[1][key], key
            for i, x in enumerate(pair):
                n = len(x['kept_visual_tokens'])
                if n in [0,576]:
                    bases[i][x['question_id'], x['layer']][n] = x['probability']
            count += 1
    assert count == 114830
    for i, r in enumerate(runs):
        rows[i] = [json.loads(x) for x in (r/'results/groups.jsonl').read_text().splitlines()]
    assert len(rows[0]) == len(rows[1]) == 8000
    images = sorted({g['image_id'] for g in rows[0]})
    assert len(images) == 199
    seed = 2026111602
    weights = np.random.default_rng(seed).multinomial(len(images),
        np.full(len(images),1/len(images)), size=5000) / len(images)
    deltas = defaultdict(lambda: defaultdict(list))
    for a,b in zip(*rows):
        for key in ['question_id','image_id','layer','kind','tokens']:
            assert a[key] == b[key]
        metric = [b['joint_gain']-a['joint_gain'], b['additive_excess']-a['additive_excess'],
                  abs(b['pure_four_way'])-abs(a['pure_four_way'])]
        deltas[a['layer'], a['kind']][a['image_id']].append(metric)
    contrasts = []
    for (layer,kind), clusters in deltas.items():
        X = np.array([np.mean(clusters[image],axis=0) for image in images])
        lo,hi = np.quantile(weights@X,[.025,.975],axis=0)
        contrasts.append(dict(layer=layer,kind=kind,comparison='OCR minus no-OCR',
            metrics={m:dict(mean=float(X[:,i].mean()),ci95=[float(lo[i]),float(hi[i])])
                     for i,m in enumerate(METRICS)}))
    baseline = []
    for layer in cfg[0]['layers']:
        by_image = defaultdict(list)
        for e in manifests[0]['examples']:
            p = [bases[i][e['question_id'],layer] for i in range(2)]
            by_image[e['image_id']].append([p[0][0],p[1][0],p[0][576],p[1][576],p[1][0]-p[0][0],p[1][576]-p[0][576]])
        X = np.array([np.mean(by_image[image],axis=0) for image in images])
        lo,hi = np.quantile(weights@X,[.025,.975],axis=0)
        names = ['empty_noocr','empty_ocr','full_noocr','full_ocr','empty_ocr_minus_noocr','full_ocr_minus_noocr']
        baseline.append(dict(layer=layer,metrics={m:dict(mean=float(X[:,i].mean()),ci95=[float(lo[i]),float(hi[i])]) for i,m in enumerate(names)}))
    report = dict(pairing='passed',matched_conditions=count,matched_group_records=8000,
        questions=200,images=199,bootstrap=5000,seed=seed,contrasts=contrasts,baselines=baseline,
        ocr_timing=dict(suffix_seconds=ocr_seconds,peak_allocated_gib=ocr_peak/2**30,
            load_seconds=cfg[1]['load_seconds'],selection_seconds=0,
            selection_note='Candidates reused; selection times in the manifest/generic analysis are inherited from no-OCR job 530920.'),
        note='Equal-image weights; paired image bootstrap; pointwise exploratory CIs without multiplicity correction. No accuracy measurement. Candidate sampling and numerical error not covered.',
        hashes={str(r/f):hashlib.sha256((r/f).read_bytes()).hexdigest() for r in runs for f in
                ['manifest.json','results/config.json','results/groups.jsonl','results/conditions.jsonl']})
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    print('All condition IDs, targets and coalition identities match exactly.')
    for x in contrasts:
        if x['layer'] == 0:
            print(x['kind'], x['metrics']['joint_gain'])
    print('BASELINES',baseline)


if __name__ == '__main__':
    main()
