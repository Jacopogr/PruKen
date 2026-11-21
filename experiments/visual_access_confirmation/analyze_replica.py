"""Paired replication estimates and numerical checks on the frozen held-out images."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np

from design_replica import HERE, MANIFEST, digest, read
from analyze_access import ORDER, LABELS, audit_conditions, summarize

SEED=2026112102
DRAWS=20000


def analyze(run,dest):
    selection=read(HERE/'cohort.json')
    assert digest(MANIFEST)==selection['manifest_sha256']
    examples={e['question_id']:e for e in read(MANIFEST)['examples']}
    qs=selection['questions']
    assert list(examples)==qs and len(qs)==len(set(qs))==100
    draws=np.random.default_rng(SEED).integers(0,len(qs),size=(DRAWS,len(qs)))
    profiles={}
    cases=[]
    tables={}
    for p in ('fp32','fp16'):
        table,audit=audit_conditions(run,p,examples,MANIFEST)
        tables[p]=table
        assert audit['backend'] in ('LlamaAttention','LlamaSdpaAttention')
        stats=summarize(table,qs)
        primary={}
        for metric in ('score','mass'):
            diff=np.array([table[q,'answer_blocked'][metric]-table[q,'prompt_blocked'][metric] for q in qs])
            lo,hi=np.quantile(diff[draws].mean(axis=1),[.0125,.9875])
            primary[metric]=dict(mean=float(diff.mean()),lo=float(lo),hi=float(hi),
                                 positive=int((diff>0).sum()),zero=int((diff==0).sum()),negative=int((diff<0).sum()))
        closure=[]
        for q in qs:
            r=table[q,'both_blocked']; base=table[q,'physical_k0']
            gap=abs(r['mass']-base['mass'])
            closure.append(dict(question=q,mass_gap=gap,token_match=r['ids']==base['ids'],score_match=r['score']==base['score']))
            for arm in ORDER:
                r=table[q,arm]
                cases.append(dict(question=q,image=examples[q]['image_id'],precision=p,arm=arm,text=r['text'],score=r['score'],
                                  mass=r['mass'],generated_token_ids=r['ids'],truncated=r['truncated']))
        profiles[p]=dict(summary=stats,audit=audit,primary=primary,
                         closure_score_matches=sum(c['score_match'] for c in closure),
                         closure_token_differences=[c for c in closure if not c['token_match']],
                         closure_largest_gap=max(closure,key=lambda c:c['mass_gap']))
    baseline = read(HERE.parent/'textvqa400/subset.json')['examples']
    baseline_images = {e['image_id'] for e in baseline}
    baseline_questions = {e['question_id'] for e in baseline}
    shared = [q for q in qs if examples[q]['image_id'] in baseline_images]
    remaining = [q for q in qs if q not in shared]
    sensitivity_draws = np.random.default_rng(SEED).integers(0, len(remaining), size=(DRAWS, len(remaining)))
    overlap = dict(shared_images=len(shared), shared_baseline_questions=sorted(baseline_questions.intersection(qs)),
                   excluded_replica_questions=shared, remaining=len(remaining), fp32={})
    for metric in ('score', 'mass'):
        diff = np.array([tables['fp32'][q,'answer_blocked'][metric] - tables['fp32'][q,'prompt_blocked'][metric]
                         for q in remaining])
        lo, hi = np.quantile(diff[sensitivity_draws].mean(axis=1), [.0125, .9875])
        overlap['fp32'][metric] = dict(mean=float(diff.mean()), lo=float(lo), hi=float(hi))
    confirmed=all(v['lo']>0 for v in profiles['fp32']['primary'].values())
    report=dict(job=run.name,cohort_sha256=digest(HERE/'cohort.json'),images=len(qs),bootstrap_draws=DRAWS,
                seed=SEED,individual_CI=.975,textvqa400_post_hoc=overlap,confirmed=confirmed,profiles=profiles,
                sensitivity={a:sum(tables['fp16'][q,a]['score']!=tables['fp32'][q,a]['score'] for q in qs) for a in ORDER})
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'summary.json').write_text(json.dumps(report,allow_nan=False,indent=2)+'\n')
    with (dest/'cases.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(cases[0]))
        writer.writeheader()
        writer.writerows(cases)
    lines=['# Replica su 100 immagini TextVQA distinte dagli studi di intervento precedenti','',
           'La replica usa tutte le 100 immagini congelate prima del run. Perdita differenziale positiva significa che '
           'bloccare la lettura del prompt riduce la metrica più di bloccare la lettura della risposta. '
           'Il campionamento bootstrap è appaiato per immagine, con correzione per i due esiti primari in FP32.',
           '', '| Metrica | Perdita differenziale FP32 (pp) | IC individuale 97,5% | Differenza FP16 (pp) |',
           '|---|---:|---:|---:|']
    for label,m in [('Score TextVQA','score'),('Massa pesata','mass')]:
        v=profiles['fp32']['primary'][m]
        lines.append(f"| {label} | {100*v['mean']:+.3f} | [{100*v['lo']:+.3f}, {100*v['hi']:+.3f}] | {100*profiles['fp16']['primary'][m]['mean']:+.3f} |")
    lines+=['',f"Criterio prespecificato di conferma: {'soddisfatto' if confirmed else 'non soddisfatto'}.",
            '', '| Condizione | Score FP32 (%) | Massa FP32 (%) | Score FP16 (%) | Massa FP16 (%) |',
            '|---|---:|---:|---:|---:|']
    for arm,label in zip(ORDER,LABELS):
        nums=[profiles[p]['summary']['means'][arm][m] for p in profiles for m in ('score','mass')]
        lines.append('| '+label+' | '+' | '.join(f'{100*n:.3f}' for n in nums)+' |')
    for p,data in profiles.items():
        s=data['summary']
        lines+=['',f"In {p.upper()}, bloccare solo la risposta conserva la sequenza ordinaria in "
                f"{s['answer_block_matches_ordinary']}/100 immagini. Bloccare solo il prompt riproduce la sequenza "
                f"della rimozione fisica in {s['prompt_block_matches_physical']}/100. Bloccare entrambi riproduce la "
                f"rimozione fisica in {s['physical_token_matches']}/100 sequenze e {data['closure_score_matches']}/100 score. "
                f"Massimo scarto di massa tra doppio blocco e rimozione fisica: {100*s['max_case_mass_gap']:.5f} pp. "
                f"Generazioni troncate: {data['audit']['truncated']}/500."]
    lines += ['', f"La baseline TextVQA400 comprende {len(shared)} delle immagini della replica e "
              f"{len(overlap['shared_baseline_questions'])} delle stesse domande. Escludendo queste immagini in "
              f"un controllo post hoc, sulle {len(remaining)} restanti si ottengono i seguenti contrasti FP32 con IC 97,5%."]
    lines.append('')
    for label, metric in [('Score TextVQA', 'score'), ('Massa pesata', 'mass')]:
        v = overlap['fp32'][metric]
        lines.append(f"- {label} {100*v['mean']:+.2f} pp [{100*v['lo']:+.2f}, {100*v['hi']:+.2f}].")
    lines+=['','Queste stime riguardano il primo blocco di LLaVA-1.5-7B, con OCR e rimozione di tutti i token visivi al layer 1. '
            'L’intervento misura il ruolo dei percorsi di accesso. La frequenza della complementarietà fra finestre richiede condizioni dedicate.',
            '', '[Tutte le condizioni](cases.csv) · [Contrasti, sensibilità e audit](summary.json)']
    (dest/'RESULTS.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('run',type=Path)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    analyze(args.run,args.output or args.run/'analysis')
