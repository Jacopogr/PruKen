"""Audit the frozen interventions, compare all arms within set and give images equal weight."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean
import sys
from design_mask import HERE, MANIFEST, ROOT, digest, patches, read, subsets
from experiment import groups
sys.path.insert(0,str(ROOT/'third_party/information-horizon/llava/eval'))

ARMS=('normal','target','control')


def audit(run, p, cases):
    from m4c_evaluator import TextVQAAccuracyEvaluator
    evaluator=TextVQAAccuracyEvaluator()
    dest=run/p
    done=read(dest/'complete.json')
    assert done['precision']==p and done['backend'] in ('LlamaSdpaAttention','LlamaAttention') and done['selection_sha256']==digest(HERE/'selection.json')
    assert run.name=='run-'+done['job']
    examples={e['question_id']:e for e in read(MANIFEST)['examples']}
    expected={(q,block,ws) for q in examples for block,sets in groups([c for c in cases if c['question']==q]).items() for ws in sets}
    probes={(a['question'],tuple(a['blocked'])) for a in done['checks']}
    assert probes=={(q,b) for q,b,s in expected if b} and len(probes)==len(done['checks'])
    raw={}
    for line in (dest/'conditions.jsonl').open():
        r=json.loads(line)
        q=r['question']
        key=q,tuple(r['blocked']),tuple(r['retained'])
        assert key not in raw and key in expected
        e=examples[q]
        variants=e['answer_variants']
        assert len(variants)==len(r['variant_logps'])
        mass=0.
        for v,logps in zip(variants,r['variant_logps']):
            assert len(v['token_ids'])==len(logps) and all(math.isfinite(z) and z<=0 for z in logps)
            mass+=v['textvqa_weight']*math.exp(sum(logps))
        assert math.isclose(r['mass'],mass,rel_tol=1e-10,abs_tol=1e-12)
        assert r['score']==round(evaluator.eval_pred_list([dict(pred_answer=r['text'],gt_answers=e['reference_answers'])]),10)
        assert 0<len(r['ids'])<=128 and (r['ids'][-1]!=2)==r['truncated']
        raw[key]=r
    assert raw.keys()==expected and len(raw)==done['conditions']
    orig=read(HERE.parent/'first_block/results/summary.json')['job']
    folder=ROOT/'artifacts/window-first-block'/orig/p
    assert read(folder/'audit.json')['status']=='passed'
    assert read(folder/'config.json')['manifest_sha256']==digest(MANIFEST)
    baseline={(q,patches(s)):r for (q,b,s),r in raw.items() if not b}
    overlaps=[]
    for line in (folder/'conditions.jsonl').open():
        r=json.loads(line)
        key=(r['question_id'],tuple(r['kept_visual_tokens']))
        if r['layer']==1 and key in baseline:
            b=baseline[key]
            overlaps.append((r['generated_token_ids']!=b['ids'],round(r['textvqa_score'],10)!=b['score'],
                             abs(math.exp(r['variant_log_weighted_mass'])-b['mass'])))
    assert len(overlaps)==len(baseline)
    report=dict(backend=done['backend'],conditions=len(raw),masks_checked=len(probes),truncated=sum(r['truncated'] for r in raw.values()),
                baseline_count=len(overlaps),baseline_tokens_changed=sum(x[0] for x in overlaps),
                baseline_scores_changed=sum(x[1] for x in overlaps),baseline_max_mass_error=max(x[2] for x in overlaps),
                max_logit_error=max(a['cache_reference_max_logit_error'] for a in done['checks']))
    if p=='fp32':
        assert not report['baseline_tokens_changed'] and report['baseline_max_mass_error']<1e-6,report
    return raw,report


def arm(raw,q,block,ws):
    rows={s:raw[q,block,s] for s in subsets(ws)}
    empty=rows[()]
    joint=rows[ws]
    best=max(r['score'] for s,r in rows.items() if s!=ws)
    return dict(empty_score=empty['score'],joint_score=joint['score'],empty_text=empty['text'],joint_text=joint['text'],
                best_proper=best,minimal=joint['score']>empty['score'] and best<=empty['score'],
                empty_mass=empty['mass'],joint_mass=joint['mass'],gain=joint['mass']-empty['mass'],
                excess=joint['mass']-empty['mass']-sum(rows[(w,)]['mass']-empty['mass'] for w in ws))


def contrast(rows):
    n,t,c=[rows[a] for a in ARMS]
    return dict(empty_control_minus_target=c['empty_mass']-t['empty_mass'],
                gain_target_minus_control=t['gain']-c['gain'],excess_target_minus_control=t['excess']-c['excess'],
                joint_target_minus_control=t['joint_mass']-c['joint_mass'],
                target_specific=t['minimal'] and not n['minimal'] and not c['minimal'],
                control_specific=c['minimal'] and not n['minimal'] and not t['minimal'])


def summary(records):
    qs=sorted({r['q'] for r in records})
    report={}
    for p in ('fp32','fp16'):
        images={}
        for q in qs:
            rr=[r[p] for r in records if r['q']==q]
            images[q]={k:mean(x['contrast'][k] for x in rr) for k in rr[0]['contrast']}
            images[q]['specific_count']=sum(x['contrast']['target_specific'] for x in rr)
            images[q]['n']=len(rr)
        record=dict(images=images,contrasts={k:mean(im[k] for im in images.values()) for k in records[0][p]['contrast']},
                    both_positive_images=sum(im['empty_control_minus_target']>0 and im['gain_target_minus_control']>0 for im in images.values()))
        record['arms']={}
        for a in ARMS:
            record['arms'][a]={k:mean(mean(r[p][a][k] for r in records if r['q']==q) for q in qs)
                               for k in ('empty_score','joint_score','empty_mass','joint_mass','gain','excess')}
            record['arms'][a]['minimal_count']=sum(r[p][a]['minimal'] for r in records)
        report[p]=record
    return report


def run_analysis(run,output):
    sel=read(HERE/'selection.json')['cases']
    results=[dict(q=c['question'],target=c['target'],control=c['control']['windows']) for c in sel]
    checks={}
    for p in ('fp32','fp16'):
        raw,checks[p]=audit(run,p,sel)
        for r in results:
            ws=tuple(r['target'])
            arms={name:arm(raw,r['q'],b,ws) for name,b in zip(ARMS,[(),ws,tuple(r['control'])])}
            r[p]=dict(**arms,contrast=contrast(arms))
    report=summary(results)
    report['audit']=checks
    report['run']=run.name
    report['selection_sha256']=digest(HERE/'selection.json')
    specific=[r for r in results if all(r[p]['contrast']['target_specific'] for p in ('fp32','fp16'))]
    report['target_specific_both']=[(r['q'],r['target']) for r in specific]
    output.mkdir(parents=True,exist_ok=True)
    (output/'summary.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    with (output/'arms.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['question','target','control','precision','arm',*results[0]['fp32']['normal']])
        w.writeheader()
        for r in results:
            for p in ('fp32','fp16'):
                for a in ARMS:
                    w.writerow(dict(question=r['q'],target=r['target'],control=r['control'],precision=p,arm=a,**r[p][a]))
    lines=['# Lettura del prompt nel primo blocco','',
           f"Sulle sette immagini selezionate, {report['fp32']['arms']['target']['minimal_count']}/22 combinazioni in FP32 "
           f"e {report['fp16']['arms']['target']['minimal_count']}/22 in FP16 sono minime dopo aver impedito ai token del "
           "prompt di leggere le finestre della combinazione. Il gruppo è minimo se migliora lo score TextVQA del vuoto "
           "e tutti i sottoinsiemi propri ottengono al massimo lo score del vuoto.",
           '', 'La massa misura la probabilità aggregata delle varianti di risposta pesate con i crediti TextVQA. '
           'Il guadagno è la differenza tra massa del gruppo e massa del vuoto nello stesso braccio.', '',
           '| Precisione | Maschera | Massa nel vuoto (%) | Massa del gruppo (%) | Guadagno (pp) | Eccesso sulla somma (pp) | Gruppi minimi su 22 |',
           '|---|---|---:|---:|---:|---:|---:|']
    for p in ('fp32','fp16'):
        for a in ARMS:
            v=report[p]['arms'][a]
            nums=' | '.join(f"{100*v[k]:.3f}" for k in ('empty_mass','joint_mass','gain','excess'))
            label={'normal':'Ordinaria','target':'Finestre bersaglio','control':'Finestre di controllo'}[a]
            lines.append(f"| {p} | {label} | {nums} | {v['minimal_count']} |")
    lines+=['', '| Precisione | Massa vuota controllo − bersaglio (pp) | Guadagno bersaglio − controllo (pp) | Massa del gruppo bersaglio − controllo (pp) | Immagini con entrambi i contrasti primari positivi |',
            '|---|---:|---:|---:|---:|']
    for p in ('fp32','fp16'):
        v=report[p]['contrasts']
        lines.append(f"| {p} | {100*v['empty_control_minus_target']:+.3f} | {100*v['gain_target_minus_control']:+.3f} | "
                     f"{100*v['joint_target_minus_control']:+.3f} | {report[p]['both_positive_images']}/7 |")
    lines+=['', '| Domanda | Gruppi | Massa vuota controllo − bersaglio (pp FP32) | Guadagno bersaglio − controllo (pp FP32) | Ripristini specifici FP32 |',
            '|---:|---:|---:|---:|---:|']
    for q,v in report['fp32']['images'].items():
        lines.append(f"| {q} | {v['n']} | {100*v['empty_control_minus_target']:+.3f} | {100*v['gain_target_minus_control']:+.3f} | {v['specific_count']} |")
    lines+=['',f"Con la maschera bersaglio, {len(specific)}/22 gruppi su {len(set(r['q'] for r in specific))}/7 immagini "
            "recuperano la minimalità in entrambi i profili e la perdono nei due confronti (attenzione ordinaria e maschera di controllo).",
            '', 'Le medie pesano allo stesso modo le sette immagini. Il controllo spaziale è una traslazione del gruppo, '
            'disgiunta dalle otto finestre originarie. Il test riguarda solo la lettura diretta del prompt al primo blocco su casi selezionati.',
            '', '[Tutti i bracci per combinazione](arms.csv) · [Contrasti e controlli numerici](summary.json)']
    (output/'RESULTS.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('run',type=Path)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    run_analysis(a.run,a.output or a.run/'analysis')
