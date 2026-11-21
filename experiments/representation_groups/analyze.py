"""Equal-image-weighted criterion comparison with paired cluster bootstrap."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import statistics

import numpy as np

from selection import KINDS

METRICS = ['joint_gain', 'additive_excess', 'pure_four_way', 'abs_four_way',
           'log_probability_four_way', 'abs_log_four_way']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('run', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    results = args.run / 'results'
    manifest = json.loads((args.run / 'manifest.json').read_text())
    done = json.loads((results / 'complete.json').read_text())
    assert done['status'] == json.loads((results / 'audit.json').read_text())['status'] == 'passed'
    groups = [json.loads(x) for x in (results / 'groups.jsonl').read_text().splitlines()]
    assert len(groups) == done['groups'] == 8000
    images = sorted({g['image_id'] for g in groups})
    assert len(images) == 199
    seed = 2026111602
    weights = np.random.default_rng(seed).multinomial(len(images),
        np.full(len(images), 1 / len(images)), size=5000) / len(images)
    arrays = {}
    rows = []
    for layer in done['layers']:
        for kind in KINDS:
            selected = [g for g in groups if g['layer'] == layer and g['kind'] == kind]
            assert len(selected) == 400 and len({g['question_id'] for g in selected}) == 200
            by_image = defaultdict(list)
            for g in selected:
                g = dict(g, abs_four_way=abs(g['pure_four_way']),
                         abs_log_four_way=abs(g['log_probability_four_way']))
                by_image[g['image_id']].append(g)
            X = np.array([[statistics.mean(g[m] for g in by_image[image]) for m in METRICS] for image in images])
            arrays[layer, kind] = X
            low, high = np.quantile(weights @ X, [.025, .975], axis=0)
            metrics = {m: dict(mean=float(X[:, i].mean()), ci95=[float(low[i]), float(high[i])])
                       for i, m in enumerate(METRICS)}
            events = {}
            for name, predicate in {
                'original_low_singletons_high_joint': lambda g: g['low_singletons_high_joint'],
                'original_low_all_proper_high_joint': lambda g: g['low_all_proper_high_joint'],
                'joint_gt5pp_excess_gt2pp': lambda g: g['joint_gain'] > .05 and g['additive_excess'] > .02,
                'abs_h4_gt1pp': lambda g: abs(g['pure_four_way']) > .01,
            }.items():
                active = [g for g in selected if predicate(g)]
                events[name] = dict(groups=len(active), images=len({g['image_id'] for g in active}))
            values = np.abs([g['pure_four_way'] for g in selected])
            tail = sorted(values, reverse=True)
            rows.append(dict(layer=layer, kind=kind, groups=400, images=len(images), metrics=metrics,
                events=events, abs_h4_quantiles=dict(zip(['median', 'p90', 'p99', 'max'],
                    np.quantile(values, [.5, .9, .99, 1]).tolist())),
                largest_abs_h4_share=float(tail[0] / sum(tail)) if sum(tail) else 0))
    contrasts = []
    for layer in done['layers']:
        for kind in KINDS[1:]:
            D = arrays[layer, kind] - arrays[layer, 'uniform']
            low, high = np.quantile(weights @ D, [.025, .975], axis=0)
            contrasts.append(dict(layer=layer, comparison=kind + '-uniform',
                metrics={m: dict(mean=float(D[:, i].mean()), ci95=[float(low[i]), float(high[i])])
                         for i, m in enumerate(METRICS)}))
    geometry = []
    for kind in KINDS:
        by_image = defaultdict(list)
        for example in manifest['examples']:
            for group in example['groups']:
                if group['kind'] == kind:
                    by_image[example['image_id']].append(group)
        geometry.append(dict(kind=kind, **{metric: statistics.mean(
            statistics.mean(g[metric] for g in by_image[image]) for image in images)
            for metric in ['mean_pair_cosine', 'mean_manhattan_distance']}))
    # Streaming condition diagnostics avoid loading all logits/condition records.
    seconds = []; peaks = []; lp = {}
    for line in (results / 'conditions.jsonl').open():
        g = json.loads(line)
        seconds.append(g['seconds']); peaks.append(g['peak_allocated_bytes'])
        lp[g['question_id'], g['layer'], tuple(g['kept_visual_tokens'])] = g['log_probability']
    assert len(seconds) == done['conditions']
    log_gains = []
    for layer in done['layers']:
        for kind in KINDS:
            by_image = defaultdict(list)
            for g in groups:
                if g['kind'] == kind and g['layer'] == layer:
                    by_image[g['image_id']].append(lp[g['question_id'], layer, tuple(g['tokens'])] - lp[g['question_id'], layer, ()])
            log_gains.append(dict(layer=layer, kind=kind,
                mean=statistics.mean(statistics.mean(v) for v in by_image.values())))
    out = dict(run=str(args.run), images=len(images), questions=200, seed=seed, bootstrap=5000,
        method='Equal image weights; average repeats/questions within image; paired image resamples; pointwise exploratory percentile CIs; no multiplicity correction.',
        rows=rows, contrasts=contrasts, geometry=geometry, log_gains=log_gains,
        timing=dict(suffix_seconds=sum(seconds), median_condition_seconds=statistics.median(seconds),
            peak_allocated_gib=max(peaks)/2**30, load_seconds=json.loads((results/'config.json').read_text())['load_seconds'],
            selector_load_seconds=manifest['selection']['load_seconds'],
            selection_seconds=sum(manifest['selection']['candidate_seconds'])),
        hashes={str(p.relative_to(args.run)): hashlib.sha256(p.read_bytes()).hexdigest() for p in
            [args.run/'manifest.json', results/'groups.jsonl', results/'conditions.jsonl', results/'config.json']})
    args.output.write_text(json.dumps(out, indent=2) + '\n')
    for row in rows:
        print(row['layer'], row['kind'], 'gain/excess/absH4 pp:',
              *[round(100*row['metrics'][m]['mean'], 5) for m in ['joint_gain', 'additive_excess', 'abs_four_way']], row['events'])
    print('GEOMETRY', geometry)
    print('TIMING', out['timing'])


if __name__ == '__main__':
    main()
