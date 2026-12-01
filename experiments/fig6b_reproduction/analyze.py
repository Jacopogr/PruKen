"""Audit records, compute image-clustered paired contrasts, write summary, CSV, figure and RESULTS.md."""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from rules import (BOOTSTRAP_SEED, BUDGETS, CRITERIA, EOS, HERE, LAYERS, PAPER, ROOT,
                   free_running_score, read, selections)
sys.path.insert(0, str(ROOT / 'third_party/information-horizon/llava/eval'))
from m4c_evaluator import TextVQAAccuracyEvaluator  # noqa: E402

ARMS = CRITERIA + ('random',)
NAMES = dict(A='First token (paper)', C='Two casings + EOS (ours)', S='Free-running sequence (appendix)',
             random='Random windows')
COLORS = dict(A='#2a78d6', C='#eb6834', S='#1baf7a')


class Bootstrap:
    """Resample images with replacement; questions sharing an image move together."""

    def __init__(self, images, draws=10000):
        keys = sorted(set(images))
        self.group = np.array([keys.index(i) for i in images])
        self.counts = np.bincount(self.group, minlength=len(keys))
        self.draws = np.random.default_rng(BOOTSTRAP_SEED).integers(len(keys), size=(draws, len(keys)))

    def __call__(self, delta):
        sums = np.bincount(self.group, weights=delta, minlength=len(self.counts))
        means = sums[self.draws].sum(1) / self.counts[self.draws].sum(1)
        lo, hi = np.quantile(means, [.025, .975])
        return dict(mean_pp=100 * float(delta.mean()), ci95_pp=[100 * float(lo), 100 * float(hi)],
                    improved=int((delta > 0).sum()), tied=int((delta == 0).sum()), worse=int((delta < 0).sum()))


def audit(examples, directory, fingerprint, partial):
    scorer = TextVQAAccuracyEvaluator()
    rows, diag = [], dict(conditions=0, truncated=0, step1_max_error=0., check_records=0, seconds=[],
                          s_early_eos=0, s_windows=0, check_max={})
    for e in examples:
        path = directory / f"{e['question_id']}.json"
        if not path.exists():
            assert partial, path
            continue
        r = read(path)
        assert r['manifest_sha256'] == fingerprint and r['image_id'] == e['image_id']
        valid = scorer._compute_answer_scores(e['reference_answers'])
        outputs_all = [r['full']]
        row = dict(question=e['question_id'], image=e['image_id'], full=r['full']['score'])
        for k in LAYERS:
            L = r['layers'][str(k)]
            for p, eos, s in zip(L['s_probs'], L['s_eos'], L['maps']['S']):
                assert abs(free_running_score(p, eos) - s) < 1e-12
                diag['s_early_eos'] += eos is not None and eos < len(e['reference_token_ids']) - 1
            diag['s_windows'] += 144
            diag['step1_max_error'] = max(diag['step1_max_error'], L['step1_error'])
            if L['checks']:
                diag['check_records'] += 1
                for name, values in L['checks'].items():
                    diag['check_max'][name] = max(diag['check_max'].get(name, 0.), max(values))
            selected = selections(e['question_id'], L['maps'])
            assert selected.keys() == L['arms'].keys()
            for name, tokens in selected.items():
                out = L['outputs'][L['arms'][name]]
                assert tuple(out['tokens']) == tokens
                row[f'{k}/{name}'] = out['score']
            for b in BUDGETS:
                base = set(selected[f'A/{b}'])
                for c in ('C', 'S'):
                    row[f'{k}/{b}/overlap_A{c}'] = len(base & set(selected[f'{c}/{b}'])) / b
            outputs_all += L['outputs']
        for out in outputs_all:
            assert valid.get(scorer.answer_processor(out['text']), 0.) == out['score']
            diag['conditions'] += 1
            diag['truncated'] += out['ids'][-1] != EOS
        diag['seconds'].append(r['seconds'])
        rows.append(row)
    return rows, diag


def analyze(directory, out, partial):
    manifest = HERE / 'input.json'
    m = read(manifest)
    fingerprint = hashlib.sha256(manifest.read_bytes()).hexdigest()
    rows, diag = audit(m['examples'], directory, fingerprint, partial)
    n = len(rows)
    boot = Bootstrap([r['image'] for r in rows])
    col = lambda name: np.array([r[name] for r in rows], dtype=np.float64)  # noqa: E731
    full = col('full')
    cells = {}
    for k in LAYERS:
        for b in BUDGETS:
            s = {a: col(f'{k}/{a}/{b}') for a in ARMS}
            cells[f'{k}/{b}'] = dict(
                scores_pct={a: 100 * v.mean() for a, v in s.items()},
                score_ci95_pct={a: boot(v)['ci95_pp'] for a, v in s.items()},
                minus_full={a: boot(v - full) for a, v in s.items()},
                C_minus_A=boot(s['C'] - s['A']), S_minus_A=boot(s['S'] - s['A']), C_minus_S=boot(s['C'] - s['S']),
                overlap={c: col(f'{k}/{b}/overlap_A{c}').mean() for c in ('C', 'S')},
                paper_A=PAPER['A'][b][k], paper_S=PAPER['S'][b].get(k))
    avg = lambda a: np.mean([col(f'{k}/{a}/{b}') for k in LAYERS for b in BUDGETS], axis=0)  # noqa: E731
    summary = dict(
        questions=n, images=len(set(r['image'] for r in rows)), complete=n == len(m['examples']),
        full_pct=100 * full.mean(), full_ci95_pct=boot(full)['ci95_pp'], paper_original_pct=PAPER['original'],
        primary=dict(A_K10_144_minus_full=cells['10/144']['minus_full']['A'],
                     C_minus_A_mean_12_cells=boot(avg('C') - avg('A')),
                     S_minus_A_mean_12_cells=boot(avg('S') - avg('A'))),
        secondary=dict(C_minus_S_mean_12_cells=boot(avg('C') - avg('S')),
                       A_minus_full_mean_K1_to_K20={b: boot(np.mean([col(f'{k}/A/{b}') for k in LAYERS[1:]], 0) - full)
                                                    for b in BUDGETS}),
        cells=cells, conditions=diag['conditions'], truncated=diag['truncated'],
        step1_max_error=diag['step1_max_error'], check_layer_records=diag['check_records'],
        check_max_errors=diag['check_max'], s_early_eos_fraction=diag['s_early_eos'] / max(1, diag['s_windows']),
        seconds_per_question=float(np.mean(diag['seconds'])), seconds_total=float(np.sum(diag['seconds'])))
    out.mkdir(parents=True, exist_ok=True)
    with (out / 'per_question.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    report(summary, out)
    try:
        figure(summary, out)
    except ImportError:
        print('matplotlib missing: rerun with --figure-only in an environment that has it')
    print(json.dumps({k: summary[k] for k in ('questions', 'full_pct', 'primary', 'truncated')}, indent=2))


def figure(s, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#8a8a85', 'axes.labelcolor': '#3d3d3a',
                         'xtick.color': '#5f5f5a', 'ytick.color': '#5f5f5a'})
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    x = np.arange(len(LAYERS))
    width = .26
    for ax, b in zip(axes, BUDGETS):
        for j, c in enumerate(CRITERIA):
            cells = [s['cells'][f'{k}/{b}'] for k in LAYERS]
            y = np.array([cell['scores_pct'][c] for cell in cells])
            ci = np.array([cell['score_ci95_pct'][c] for cell in cells]).T
            ax.bar(x + (j - 1) * width, y, width - .03, color=COLORS[c], label=NAMES[c], zorder=2)
            ax.errorbar(x + (j - 1) * width, y, yerr=[y - ci[0], ci[1] - y], fmt='none', ecolor='#3d3d3a',
                        elinewidth=.8, capsize=2, zorder=3)
        rnd = [s['cells'][f'{k}/{b}']['scores_pct']['random'] for k in LAYERS]
        ax.plot(x, rnd, 'D', ms=5, mfc='white', mec='#5f5f5a', mew=1.2, ls='none', label=NAMES['random'], zorder=4)
        paper = [PAPER['A'][b][k] for k in LAYERS]
        ax.plot(x - width, paper, '_', ms=14, mew=2, color='#141413', ls='none', label='Paper Fig. 6b (first token)',
                zorder=4)
        ax.axhline(s['full_pct'], color='#c0392b', ls='--', lw=1.2, label=f"Unpruned, this sample ({s['full_pct']:.1f})",
                   zorder=1)
        ax.axhline(PAPER['original'], color='#8a8a85', ls=':', lw=1.2, label='Unpruned, paper (58.3)', zorder=1)
        ax.set_xticks(x, [str(k) for k in LAYERS])
        ax.set_xlabel('Pruning layer K')
        ax.set_title(f'Keep {b} of 576 visual tokens ({round(100 - 100 * b / 576)}% pruned)', fontsize=10)
        ax.grid(axis='y', color='#e6e5e0', lw=.6, zorder=0)
        ax.spines[['top', 'right']].set_visible(False)
    low = min(min(c['score_ci95_pct'][a][0] for a in ARMS) for c in s['cells'].values())
    axes[0].set_ylim(max(0, 5 * np.floor((low - 2) / 5)), None)
    axes[0].set_ylabel('TextVQA accuracy (%)')
    handles, labels = axes[0].get_legend_handles_labels()
    order = sorted(range(len(labels)), key=lambda i: (labels[i] not in NAMES.values() or labels[i] == NAMES['random'], i))
    handles, labels = [handles[i] for i in order], [labels[i] for i in order]
    fig.legend(handles, labels, loc='lower center', ncol=4, frameon=False, fontsize=8, bbox_to_anchor=(.5, -.02))
    fig.tight_layout(rect=(0, .12, 1, 1))
    fig.savefig(out / 'fig6b_reproduction.pdf')
    fig.savefig(out / 'fig6b_reproduction.png', dpi=200)
    plt.close(fig)


def report(s, out):
    est = lambda d: f"{d['mean_pp']:+.2f} [{d['ci95_pp'][0]:+.2f}, {d['ci95_pp'][1]:+.2f}]"  # noqa: E731
    p = s['primary']
    lines = ['# Fig. 6b reproduction with three information estimators', '',
             f"LLaVA-1.5-7B, TextVQA val with OCR prompts, {s['questions']} questions on {s['images']} images"
             f"{'' if s['complete'] else ' (PARTIAL RUN)'}. Unpruned score {s['full_pct']:.2f}% "
             f"(paper, full val: {s['paper_original_pct']}). Intervals: 95% paired bootstrap, images resampled.", '',
             '## Primary contrasts (pp)', '',
             f"- Paper headline, first token, K10, keep 144, minus unpruned: {est(p['A_K10_144_minus_full'])}",
             f"- Ours (C) minus first token (A), mean over 12 layer x budget cells: {est(p['C_minus_A_mean_12_cells'])}",
             f"- Appendix sequence (S) minus first token (A), same average: {est(p['S_minus_A_mean_12_cells'])}",
             f"- Secondary: C minus S, same average: {est(s['secondary']['C_minus_S_mean_12_cells'])}", '',
             '## Accuracy by cell (%)', '',
             '| K | Keep | A | C | S | Random | Paper A | Paper S | C - A (pp) | S - A (pp) | A - unpruned (pp) |',
             '|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|']
    for k in LAYERS:
        for b in BUDGETS:
            c = s['cells'][f'{k}/{b}']
            sc = c['scores_pct']
            ps = '' if c['paper_S'] is None else f"{c['paper_S']:.1f}"
            lines.append(f"| {k} | {b} | {sc['A']:.2f} | {sc['C']:.2f} | {sc['S']:.2f} | {sc['random']:.2f} | "
                         f"{c['paper_A']:.1f} | {ps} | {est(c['C_minus_A'])} | {est(c['S_minus_A'])} | "
                         f"{est(c['minus_full']['A'])} |")
    lines += ['', f"Audit: {s['conditions']} generations, {s['truncated']} hit the 128-token cap (included). "
              f"Max |S step-1 − A| = {s['step1_max_error']:.2e}. Validation on {s['check_layer_records']} layer records, "
              f"max errors {json.dumps({k: round(v, 5) for k, v in s['check_max_errors'].items()})}. "
              f"Windows where free-running decoding emitted EOS before the reference ended: "
              f"{100 * s['s_early_eos_fraction']:.1f}%.", '',
              '[Protocol](../PROTOCOL.txt) · [Summary](summary.json) · [Per-question scores](per_question.csv) · '
              '[Figure](fig6b_reproduction.pdf)']
    (out / 'RESULTS.md').write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('directory', type=Path)
    cli.add_argument('out', type=Path)
    cli.add_argument('--partial', action='store_true')
    cli.add_argument('--figure-only', action='store_true', help='redraw from OUT/summary.json; DIRECTORY ignored')
    a = cli.parse_args()
    if a.figure_only:
        figure(read(a.out / 'summary.json'), a.out)
    else:
        analyze(a.directory, a.out, a.partial)
