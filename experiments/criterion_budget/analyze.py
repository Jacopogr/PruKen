"""Re-score every decoded answer, audit the frozen choices and compute image-paired contrasts."""
import argparse
import csv
import hashlib
import math
import sys
import json
from pathlib import Path
import numpy as np

from design import BUDGETS, HERE, LAYERS, ROOT, choices, read
sys.path.insert(0,str(ROOT/'third_party/information-horizon/llava/eval'))
from m4c_evaluator import TextVQAAccuracyEvaluator


def paired(delta, draws):
    limits = np.quantile(delta[draws].mean(axis=1), [.025,.975])
    return dict(mean_pp=100*float(delta.mean()), ci95_pp=(100*limits).tolist(),
                improved=int((delta>0).sum()), tied=int((delta==0).sum()), worse=int((delta<0).sum()))


def analyze(manifest, directory, out):
    m = read(manifest)
    checksum = hashlib.sha256(manifest.read_bytes()).hexdigest()
    examples = m['examples']
    n = len(examples)
    assert n == len({e['image_id'] for e in examples})
    assert {p.stem for p in directory.glob('*.json')} == {str(e['question_id']) for e in examples}
    scorer = TextVQAAccuracyEvaluator()
    pilot = m.get('stage') == 'pilot'
    history = {}
    if pilot:
        with (HERE.parent/'simple_criterion/results/per_image.csv').open() as f:
            history = {int(r['question']):r for r in csv.DictReader(f)}
    anchor_discrepancies = []
    rows,elapsed,upstream_errors = [],[],[]
    truncated = conditions = 0
    for e in examples:
        q = e['question_id']
        record = read(directory/f'{q}.json')
        assert record['image_id']==e['image_id'] and record['manifest_sha256']==checksum
        elapsed.append(record['seconds'])
        row = dict(image=e['image_id'],question=q)
        scores = scorer._compute_answer_scores(e['reference_answers'])
        for k in LAYERS:
            r = record['layers'][str(k)]
            upstream_errors.extend(r['checks'])
            assert all(len(v)==145 and np.isfinite(v).all() for v in r['maps'].values())
            selected = choices(e,r['maps'],r['anchor'],k)
            assert selected.keys()==r['arms'].keys()
            outputs = r['outputs']
            assert len(set(selected.values()))==len(outputs)
            for output in outputs:
                assert scores.get(scorer.answer_processor(output['text']),0.)==output['score']
                assert 1<=len(output['ids'])<=128
                if output['ids'][-1]!=2:
                    assert len(output['ids'])==128
                    truncated += 1
                conditions += 1
            for name, ids in selected.items():
                output = outputs[r['arms'][name]]
                assert tuple(output['tokens'])==ids and list(ids)==sorted(set(ids))
                row[f'{k}/{name}']=output['score']
                if pilot and name.startswith('anchor/'):
                    oldkey = 'first_probability' if name.endswith('/first') else 'canonical_case_eos'
                    prev = history[q]
                    if list(ids)!=json.loads(prev[oldkey+'_patches']) or output['text']!=prev[oldkey+'_answer'] or float(prev[oldkey])!=output['score']:
                        anchor_discrepancies.append((q,name))
            for b in BUDGETS:
                x = set(selected[f'{b}/first']); y = set(selected[f'{b}/simple'])
                assert len(x)==len(y)==b
                row[f'{k}/{b}/overlap']=len(x&y)/b
                row[f'{k}/{b}/random_mean']=np.mean([row[f'{k}/{b}/random{i}'] for i in range(3)])
        rows.append(row)
    if pilot:
        assert len(upstream_errors)==12 and max(upstream_errors)<=.005
    draws = np.random.default_rng(2026112202).integers(n,size=(10000,n))
    def col(name):
        return np.array([r[name] for r in rows])
    cells = {}
    for k in LAYERS:
        for b in BUDGETS:
            name = f'{k}/{b}'
            scores = {s:col(f'{name}/{s}') for s in ['simple','first','random_mean']}
            cells[name] = dict(scores_pct={s:100*v.mean() for s,v in scores.items()},
                simple_minus_first=paired(scores['simple']-scores['first'],draws),
                simple_minus_random=paired(scores['simple']-scores['random_mean'],draws),
                first_minus_random=paired(scores['first']-scores['random_mean'],draws),
                distinct_choices=int((col(name+'/overlap')<1).sum()),shared_fraction=col(name+'/overlap').mean())
    def delta(name):
        return col(name+'/simple')-col(name+'/first')
    sd = float(delta('3/72').std(ddof=1))
    summary = dict(images=n,conditions=conditions,truncated=truncated,primary=cells['3/72']['simple_minus_first'],
        primary_sd=sd,cells=cells,controls_pct={f'{k}/{arm}':100*col(f'{k}/{arm}').mean() for k in LAYERS for arm in ['empty','full']},
        anchor=paired(delta('0/anchor'),draws),
        anchor_scores_pct={s:100*col('0/anchor/'+s).mean() for s in ['first','simple']},
        candidate_change_at_4=paired(delta('0/4')-delta('0/anchor'),draws),
        four_minus_72={k:paired(delta(f'{k}/4')-delta(f'{k}/72'),draws) for k in LAYERS},
        seconds_per_image=np.mean(elapsed),seconds_total=sum(elapsed),
        upstream_p1_errors=upstream_errors,anchor_historical_discrepancies=anchor_discrepancies)
    if pilot:
        summary['planned_n']=max(336,math.ceil((1.96*sd/.025)**2))
    out.mkdir(exist_ok=True,parents=True)
    with (out/'per_image.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:summary[k] for k in ('images','primary','primary_sd','seconds_per_image','anchor_historical_discrepancies')},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('manifest','directory','out'): p.add_argument(key,type=Path)
    args=p.parse_args()
    analyze(args.manifest,args.directory,args.out)
