"""CPU analysis of window-group records: interaction per group and aggregate tables.

For every group and readout r, with base = no window (primary) or the context:
  joint_gain  = r(base ∪ G) − r(base)
  sum_singles = Σ_w [r(base ∪ {w}) − r(base)]
  excess      = joint_gain − sum_singles        (> 0 superadditive, < 0 redundant)
  excess_vs_random = excess − mean excess of the random draws for the same
                     example, layer, comparison, start and size.
Aggregates average over examples (random draws first averaged within an example)
with 95% bootstrap intervals over examples.
"""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np

import protocol as P

BOOTSTRAP = 2000
KEY = ['layer', 'comparison', 'start_label', 'criterion', 'size', 'readout']


def load_records(dirs):
    records = {}
    for d in dirs:
        for path in sorted(Path(d).rglob('records.jsonl')):
            for line in path.read_text().splitlines():
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue  # truncated last line of an interrupted shard
                records[(r['question_id'], r['layer'])] = r
    return records


def group_rows(record):
    table = {tuple(c['windows']): c for c in record['conditions']}
    reference = record['reference_ids']
    cache = {}

    def readout(windows):
        key = tuple(sorted(windows))
        if key not in cache:
            c = table[key]
            cache[key] = P.readouts(c['logprobs'], reference, c['argmax_ok'])
        return cache[key]

    rows = []
    for g in record['groups']:
        base = record['context'] if g['comparison'] == 'context' else []
        for name in P.READOUTS:
            if readout(base)[name] is None:
                continue
            stats = P.interaction(lambda s: float(readout(s)[name]), base, g['windows'])
            rows.append(dict(question_id=record['question_id'], layer=record['layer'],
                             comparison=g['comparison'], start_label=g['start_label'],
                             start_window=g['start_window'], criterion=g['criterion'], draw=g['draw'],
                             size=g['size'], readout=name, base_value=float(readout(base)[name]), **stats))
    random_mean = {}
    for r in rows:
        if r['criterion'] == 'random':
            random_mean.setdefault(_cell(r), []).append(r['excess'])
    for r in rows:
        draws = random_mean.get(_cell(r))
        r['excess_vs_random'] = r['excess']-float(np.mean(draws)) if draws else None
    return rows


def _cell(r):
    return (r['question_id'], r['layer'], r['comparison'], r['start_label'], r['size'], r['readout'])


def bootstrap_ci(values, rng):
    values = np.asarray(values, dtype=float)
    if len(values) < 2:
        return [None, None]
    means = values[rng.integers(0, len(values), size=(BOOTSTRAP, len(values)))].mean(1)
    return [float(np.quantile(means, .025)), float(np.quantile(means, .975))]


def summarize(rows):
    rng = np.random.default_rng(P.SEED)
    per_example = {}
    for r in rows:
        k = tuple(r[x] for x in KEY)
        per_example.setdefault(k, {}).setdefault(r['question_id'], []).append(r)
    summary = []
    for k in sorted(per_example, key=lambda k: tuple(str(x) for x in k)):
        examples = per_example[k].values()
        def mean_of(field):
            return [float(np.mean([r[field] for r in rs])) for rs in examples
                    if all(r[field] is not None for r in rs)]
        excess, adjusted = mean_of('excess'), mean_of('excess_vs_random')
        item = dict(zip(KEY, k), n_examples=len(excess),
                    mean_joint_gain=float(np.mean(mean_of('joint_gain'))),
                    mean_sum_singles=float(np.mean(mean_of('sum_singles'))),
                    mean_best_single=float(np.mean(mean_of('best_single'))),
                    mean_excess=float(np.mean(excess)), ci_excess=bootstrap_ci(excess, rng),
                    share_positive_excess=float(np.mean([v > 0 for v in excess])))
        if k[KEY.index('criterion')] != 'random' and adjusted:
            item.update(mean_excess_vs_random=float(np.mean(adjusted)), ci_excess_vs_random=bootstrap_ci(adjusted, rng))
        summary.append(item)
    return summary


def completeness(records, expected_layers, manifest=None):
    ids = sorted({q for q, _ in records} | ({e['question_id'] for e in manifest['examples']} if manifest else set()))
    missing = [[q, layer] for q in ids for layer in expected_layers if (q, layer) not in records]
    skipped = [[q, layer, c] for (q, layer), r in sorted(records.items()) for c in r.get('skipped', [])]
    return dict(complete=not missing, expected=len(ids)*len(expected_layers), present=len(records),
                missing=missing, skipped_comparisons=skipped)


def write_csv(path, rows):
    if not rows:
        path.write_text('')
        return
    fields = list(rows[0])
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: json.dumps(v) if isinstance(v, list) else v for k, v in r.items()})


def plot(summary, out):
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        return False
    cells = [s for s in summary if s['readout'] == 'p_first' and s['comparison'] == 'primary']
    layers = sorted({s['layer'] for s in cells})
    starts = [x for x in P.START_LABELS if any(s['start_label'] == x for s in cells)]
    fig, axes = plt.subplots(len(starts), len(layers), figsize=(3*len(layers), 2.6*len(starts)),
                             squeeze=False, sharex=True, sharey=True)
    for i, start in enumerate(starts):
        for j, layer in enumerate(layers):
            ax = axes[i][j]
            for criterion in P.CRITERIA+['random']:
                pts = sorted((s['size'], s['mean_excess']) for s in cells
                             if s['layer'] == layer and s['start_label'] == start and s['criterion'] == criterion)
                if pts:
                    ax.plot(*zip(*pts), marker='o', label=criterion,
                            color='0.5' if criterion == 'random' else None, linestyle='--' if criterion == 'random' else '-')
            ax.axhline(0, color='0.8', linewidth=.8)
            ax.set_title(f'layer {layer}, start {start}', fontsize=8)
            ax.set_xticks(P.SIZES)
    axes[0][0].legend(fontsize=6)
    fig.supxlabel('windows in group'); fig.supylabel('excess over additivity (p_first)')
    fig.tight_layout()
    fig.savefig(out/'excess_by_size.png', dpi=150)
    return True


def analyze(dirs, out, expected_layers=P.LAYERS, manifest=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    records = load_records(dirs)
    rows = [r for record in records.values() for r in group_rows(record)]
    summary = summarize(rows)
    comp = completeness(records, expected_layers, manifest)
    write_csv(out/'group_metrics.csv', rows)
    write_csv(out/'summary.csv', summary)
    (out/'summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    (out/'completeness.json').write_text(json.dumps(comp, indent=2)+'\n')
    plotted = plot(summary, out)
    return dict(rows=rows, summary=summary, completeness=comp, plotted=plotted)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('dirs', type=Path, nargs='+', help='run or shard directories containing records.jsonl')
    p.add_argument('--output', type=Path, help='default: <first dir>/analysis')
    p.add_argument('--manifest', type=Path, help='also flag manifest examples with no record')
    p.add_argument('--layers', type=int, nargs='+', default=P.LAYERS)
    p.add_argument('--allow-incomplete', action='store_true')
    args = p.parse_args()
    manifest = json.loads(args.manifest.read_text()) if args.manifest else None
    result = analyze(args.dirs, args.output or args.dirs[0]/'analysis', args.layers, manifest)
    comp = result['completeness']
    print(json.dumps(dict(groups=len(result['rows'])//len(P.READOUTS) if result['rows'] else 0,
                          cells=len(result['summary']), complete=comp['complete'], missing=len(comp['missing']),
                          skipped=len(comp['skipped_comparisons']), plot=result['plotted']), indent=2))
    if not comp['complete'] and not args.allow_incomplete:
        sys.exit('incomplete records (use --allow-incomplete for partial runs)')


if __name__ == '__main__':
    main()
