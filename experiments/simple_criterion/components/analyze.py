"""Post-hoc K0 ablation from frozen per-quartet likelihoods. No inference."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ORDER = {'uniform': 0, 'diverse': 1, 'question_top': 2}
NAMES = ['first', 'teacher_first', 'sequence', 'sequence_eos', 'sequence_case', 'sequence_case_eos', 'first_case']


def logmass(variants, eos):
    # Without EOS a target is a prefix event. Drop nested prefixes before summing.
    paths = {tuple(v['token_ids'] if eos else v['token_ids'][:-1]):
             sum(v['logps'] if eos else v['logps'][:-1]) for v in variants}
    terms = [lp for path, lp in paths.items() if not any(path[:i] in paths for i in range(1, len(path)))]
    maximum = max(terms)
    return maximum + math.log(sum(math.exp(lp-maximum) for lp in terms))


def values(row, example):
    canonical = example['reference_token_ids'] + [2]
    target = example['target_answer']
    spellings = {target, target[:1].upper() + target[1:]}
    variants = [v for v in row['answer_variants'] if spellings.intersection(v['aliases'])]
    ref, = [v for v in variants if v['token_ids'] == canonical]
    # The canonical pass wins ties when both spellings start with the same ID.
    initials = {ref['token_ids'][0]:ref['logps'][0]}
    for v in variants:
        initials.setdefault(v['token_ids'][0],v['logps'][0])
    first_case = math.log(sum(math.exp(lp) for lp in initials.values()))
    return [row['first_probability'], ref['logps'][0], sum(ref['logps'][:-1]),
            sum(ref['logps']), logmass(variants, False), logmass(variants, True), first_case]


def main(run, out):
    examples = json.loads((run/'manifest.json').read_text())['examples']
    conditions = {}
    for row in map(json.loads, (run/'results/conditions.jsonl').read_text().splitlines()):
        if row['layer'] == 0 and len(row['kept_visual_tokens']) == 4:
            conditions[row['question_id'], tuple(row['kept_visual_tokens'])] = row
    with (HERE.parent/'results/per_image.csv').open() as f:
        previous = {r['image']:r for r in csv.DictReader(f)}
    scores = []
    for e in examples:
        groups = sorted(e['groups'], key=lambda g:(ORDER[g['kind']],g['repeat']))
        rows = [conditions[e['question_id'],tuple(g['tokens'])] for g in groups]
        chosen = np.argmax([values(r,e) for r in rows], axis=0)
        for idx, old in [(0,'first_probability'),(5,'canonical_case_eos')]:
            r = rows[chosen[idx]]
            p = previous[e['image_id']]
            assert r['kept_visual_tokens'] == json.loads(p[old+'_patches']) and r['textvqa_score'] == float(p[old])
        scores.append([rows[i]['textvqa_score'] for i in chosen])
    assert len(scores) == len({e['image_id'] for e in examples}) == len(previous) == 336
    scores = np.array(scores)
    draws = np.random.default_rng(2026112301).integers(len(scores),size=(10000,len(scores)))
    def stats(d):
        return dict(pp=100*d.mean(), ci95_pp=(100*np.quantile(d[draws].mean(axis=1),[.025,.975])).tolist(),
                    improved=int(sum(d>1e-10)), worse=int(sum(d< -1e-10)))
    pairs = [(2,0),(2,1),(1,0),(3,2),(5,3),(4,2),(5,4),(5,0),(6,1),(5,6)]
    contrasts = {f'{NAMES[a]} minus {NAMES[b]}':stats(scores[:,a]-scores[:,b]) for a,b in pairs}
    result = dict(n=len(scores), scope='post hoc, K0, six quartets; pointwise paired 95% percentile bootstrap',
        mean_pct=dict(zip(NAMES,100*scores.mean(axis=0))), contrasts=contrasts,
        eos_case_interaction=stats((scores[:,5]-scores[:,3])-(scores[:,4]-scores[:,2])))
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out.read_text())


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('run',type=Path)
    p.add_argument('--output',type=Path,default=HERE/'summary.json')
    args=p.parse_args()
    main(args.run,args.output)
