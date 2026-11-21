"""Re-score, check historical overlap, and tabulate the paired factorial contrasts."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean
import sys

from measure import ARMS, FOCUS, HERE, MANIFEST, digest, read
from design_mask import ROOT
sys.path.insert(0,str(ROOT/'third_party/information-horizon/llava/eval'))
from m4c_evaluator import TextVQAAccuracyEvaluator

ORDER=['ordinary','prompt_blocked','answer_blocked','both_blocked','physical_k0']
LABELS=['Entrambi consentiti','Prompt bloccato','Risposta bloccata','Entrambi bloccati','Rimozione prima del blocco']


def audit_conditions(run,p,examples,manifest_path):
    path=run/p
    done=read(path/'audit.json')
    assert done['manifest_sha256']==digest(manifest_path) and done['precision']==p and run.name=='run-'+done['job']
    checks=done['checks']
    assert len(checks)==4*len(examples) and {(v['question'],v['arm']) for v in checks}=={(q,a) for q in examples for a in ARMS}
    evaluator=TextVQAAccuracyEvaluator()
    table={}
    for line in (path/'conditions.jsonl').open():
        r=json.loads(line)
        q=r['question']
        key=q,r['arm']
        e=examples[q]
        assert key not in table and r['image']==e['image_id']
        assert r['score']==round(evaluator.eval_pred_list([dict(pred_answer=r['text'],gt_answers=e['reference_answers'])]),10)
        vs=e['answer_variants']
        assert len(vs)==len(r['variant_logps'])
        for v,lp in zip(vs,r['variant_logps']):
            assert len(lp)==len(v['token_ids']) and all(math.isfinite(x) and x<=0 for x in lp)
        expected=sum(v['textvqa_weight']*math.exp(sum(lp)) for v,lp in zip(vs,r['variant_logps']))
        assert math.isclose(expected,r['mass'],abs_tol=1e-12,rel_tol=1e-10)
        assert 0<len(r['ids'])<=128 and r['truncated']==(r['ids'][-1]!=2)
        table[key]=r
    assert set(table)=={(q,a) for q in examples for a in ORDER}
    return table,dict(truncated=sum(r['truncated'] for r in table.values()),backend=done['backend'],
                      max_cache_logit_error=max(c['max_cache_logit_error'] for c in checks))


def audit(run,p,examples):
    table,checks=audit_conditions(run,p,examples,MANIFEST)
    job=read(HERE.parent/'first_block/results/summary.json')['job']
    parent=MANIFEST.parent/job/p
    assert read(parent/'audit.json')['status']=='passed' and read(parent/'config.json')['manifest_sha256']==digest(MANIFEST)
    overlap=[]
    for line in (parent/'conditions.jsonl').open():
        r=json.loads(line)
        if r['kept_visual_tokens']:
            continue
        t=table[r['question_id'],'ordinary' if r['layer']==1 else 'physical_k0']
        overlap.append((r['generated_token_ids']!=t['ids'],round(r['textvqa_score'],10)!=t['score'],abs(math.exp(r['variant_log_weighted_mass'])-t['mass'])))
    assert len(overlap)==2*len(examples)
    historical=dict(count=len(overlap),tokens_changed=sum(t[0] for t in overlap),score_changed=sum(t[1] for t in overlap),
                    max_mass_delta=max(t[2] for t in overlap))
    if p=='fp32':
        assert not historical['tokens_changed'] and not historical['score_changed'] and historical['max_mass_delta']<=1e-6
    return table,dict(historical=historical,**checks)


def summarize(table,qs):
    means={a:{m:mean(table[q,a][m] for q in qs) for m in ('score','mass')} for a in ORDER}
    metrics={}
    for m in ('score','mass'):
        normal,prompt,answer,both,physical=[means[a][m] for a in ORDER]
        metrics[m]=dict(loss_prompt=normal-prompt,loss_answer=normal-answer,loss_both=normal-both,
                        factorial=normal-prompt-answer+both,both_minus_physical=both-physical)
    return dict(means=means,contrasts=metrics,
                answer_block_matches_ordinary=sum(table[q,'answer_blocked']['ids']==table[q,'ordinary']['ids'] for q in qs),
                prompt_block_matches_physical=sum(table[q,'prompt_blocked']['ids']==table[q,'physical_k0']['ids'] for q in qs),
                physical_token_matches=sum(table[q,'physical_k0']['ids']==table[q,'both_blocked']['ids'] for q in qs),
                max_case_mass_gap=max(abs(table[q,'physical_k0']['mass']-table[q,'both_blocked']['mass']) for q in qs))


def export(run,dest):
    examples={e['question_id']:e for e in read(MANIFEST)['examples']}
    assert len(examples)==7
    qs=sorted(examples)
    dest.mkdir(parents=True,exist_ok=True)
    report=dict(job=run.name,focus=FOCUS)
    tables={}
    with (dest/'cases.csv').open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['question','image','focus','precision','condition','text','score','weighted_mass','generated_token_ids'])
        for p in ('fp32','fp16'):
            table,checks=audit(run,p,examples)
            tables[p]=table
            report[p]=dict(all=summarize(table,qs),focus=summarize(table,FOCUS),checks=checks)
            for q in qs:
                for a in ORDER:
                    r=table[q,a]
                    writer.writerow([q,r['image'],q in FOCUS,p,a,r['text'],r['score'],r['mass'],r['ids']])
    (dest/'summary.json').write_text(json.dumps(report,allow_nan=False,indent=2)+'\n')
    lines=['# Accesso visivo di prompt e risposta nel primo blocco','',
           'Rimuoviamo tutti i token visivi prima del secondo blocco. La riga finale di controllo li rimuove prima del primo. '
           'Le medie assegnano peso uguale alle sette immagini. La massa somma le probabilità delle risposte annotate, '
           'terminate con EOS e pesate con il credito TextVQA.','',
           '| Condizione | Score FP32 (%) | Massa FP32 (%) | Score FP16 (%) | Massa FP16 (%) |',
           '|---|---:|---:|---:|---:|']
    for a,label in zip(ORDER,LABELS):
        values=[report[p]['all']['means'][a][m] for p in tables for m in ('score','mass')]
        lines.append('| '+label+' | '+' | '.join(f'{100*v:.3f}' for v in values)+' |')
    lines+=['','| Domanda | Ordinario | Prompt bloccato | Risposta bloccata | Entrambi bloccati | Rimozione al layer 0 |',
            '|---:|---|---|---|---|---|']
    for q in qs:
        row=[tables['fp32'][q,a] for a in ORDER]
        lines.append(f"| {q} | "+' | '.join(f"{r['text'].replace('|','/')} ({r['score']:g})" for r in row)+' |')
    for p in tables:
        v=report[p]['all']
        lines+=['',f"Nel profilo {p.upper()}, bloccare soltanto la risposta riproduce la sequenza ordinaria "
                f"su {v['answer_block_matches_ordinary']}/7 domande. Bloccare soltanto il prompt riproduce la sequenza "
                f"della rimozione fisica su {v['prompt_block_matches_physical']}/7 domande. Il doppio blocco e la rimozione fisica producono sequenze identiche su "
                f"{v['physical_token_matches']}/7 domande. La massima differenza di massa per immagine è "
                f"{100*v['max_case_mass_gap']:.6f} pp."]
    lines+=['','Le tre domande prespecificate con credito pieno dopo il primo blocco sono 34809, 34983 e 35678. '
            'Le misure si riferiscono al controllo visivamente vuoto e a sette casi selezionati su TextVQA con OCR.',
            '', '[Tutte le risposte, i token e le masse](cases.csv) · [Contrasti fattoriali, sottogruppo e audit](summary.json)']
    (dest/'RESULTS.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('run',type=Path)
    parser.add_argument('--output',type=Path)
    a=parser.parse_args()
    export(a.run,a.output or a.run/'analysis')
