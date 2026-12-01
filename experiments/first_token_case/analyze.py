"""Audit all three arms; summarize the frozen paired contrasts by image."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'criterion_budget'))
from analyze import paired
from design import ROOT, ranking, read, simple_paths
from m4c_evaluator import TextVQAAccuracyEvaluator

ARMS = {'A':'first','B':'first_case','C':'simple'}


def analyze_results(run, out):
    scorer = TextVQAAccuracyEvaluator()
    manifest = HERE/'input.json'
    data = read(manifest)
    entries = data['examples']
    fingerprint = hashlib.sha256(manifest.read_bytes()).hexdigest()
    n = len(entries)
    assert n == len({e['image_id'] for e in entries}) == 384
    assert not set(data['excluded']).intersection(e['image_id'] for e in entries)
    assert {p.stem for p in (run/'main').glob('*.json')} == {str(e['question_id']) for e in entries}
    assert len(list((run/'checks').glob('*.json'))) == 8
    rows = []
    conditions = truncated = 0
    for e in entries:
        r = read(run/'main'/f"{e['question_id']}.json")
        initials = sorted({p[0] for p in simple_paths(e)})
        assert r['initial_ids']==initials and r['manifest_sha256']==fingerprint and r['image']==e['image_id']
        a = r['arms']
        answer_scores = scorer._compute_answer_scores(e['reference_answers'])
        row = dict(image=e['image_id'], question=e['question_id'], initial_ids=len(initials))
        unique = {}
        for name,key in ARMS.items():
            arm=a[key]
            assert len(r['maps'][key])==144 and arm['tokens']==sorted(ranking(r['maps'][key])[:72])
            assert len(arm['tokens'])==len(set(arm['tokens']))==72
            assert answer_scores.get(scorer.answer_processor(arm['text']),0.)==arm['score']
            assert 1<=len(arm['ids'])<=128 and (arm['ids'][-1]==2 or len(arm['ids'])==128)
            selected = tuple(arm['tokens'])
            if selected in unique: assert unique[selected]==arm
            unique[selected]=arm
            row[name]=arm['score']
        if len(initials)==1: assert r['maps']['first']==r['maps']['first_case']
        for l,h in [('B','A'),('C','B'),('C','A')]:
            row[l+h+'_different']=a[ARMS[l]]['tokens']!=a[ARMS[h]]['tokens']
        conditions+=len(unique)
        truncated+=sum(v['ids'][-1]!=2 for v in unique.values())
        rows.append(row)
    draws=np.random.default_rng(2026112303).integers(n,size=(10000,n))
    scores={name:np.array([r[name] for r in rows]) for name in ARMS}
    contrasts={}
    for l,h in [('B','A'),('C','B'),('C','A')]:
        delta=scores[l]-scores[h]
        contrasts[l+h]=dict(**paired(delta,draws),changed_sets=sum(r[l+h+'_different'] for r in rows))
    summary=dict(job=run.name,images=n,checks=8,single_initial_id=sum(r['initial_ids']==1 for r in rows),
                 conditions=conditions,truncated=truncated,scores_pct={k:100*v.mean() for k,v in scores.items()},
                 contrasts=contrasts,primary_confirmed=contrasts['BA']['ci95_pp'][0]>0)
    out.mkdir(parents=True,exist_ok=True)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    with (out/'per_image.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    verdict='superato' if summary['primary_confirmed'] else 'insoddisfatto'
    lines=['# Effetto della grafia sul primo token a K3/72','',
        f"Criterio primario {verdict} su {n} immagini nuove. Tutti i selettori usano le annotazioni, con OCR e decoding greedy.",
        '',f"Score medi TextVQA: A (primo token canonico) {100*scores['A'].mean():.2f}%, B (primo token delle due grafie) {100*scores['B'].mean():.2f}%, C (sequenza con entrambe le grafie ed EOS) {100*scores['C'].mean():.2f}%.",
        '', '| Contrasto | Differenza (pp) | IC appaiato 95% | Migliori / pari / peggiori | ID di patch diversi |',
        '|---|---:|---|---|---:|']
    for key,label in [('BA','B − A, primario'),('CB','C − B, secondario'),('CA','C − A, descrittivo')]:
        d=contrasts[key];lo,hi=d['ci95_pp']
        lines.append(f"| {label} | {d['mean_pp']:+.2f} | [{lo:+.2f}, {hi:+.2f}] | {d['improved']} / {d['tied']} / {d['worse']} | {d['changed_sets']} |")
    lines+=['',f"Su {summary['single_initial_id']} immagini i due primi ID coincidono. Audit di {conditions} generazioni distinte, {truncated} troncate e incluse. Il protocollo lascia aperta l’equivalenza di B e C.",
            '', '[Protocollo](../PROTOCOL.txt) · [Dati per immagine](per_image.csv) · [Stime complete](summary.json)']
    (out/'RESULTS.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('run',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    analyze_results(args.run,args.out)
