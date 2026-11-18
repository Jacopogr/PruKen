"""All-subset answer-set contrasts with paired image-level pilot summaries."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import numpy as np
from effects import effects,decoded_flags

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'experiments/measurement_confirmation'))
from variants import logsumexp

METRICS=['first_probability','first_log_probability','weighted_mass','weighted_log_mass',
         'unweighted_mass','unweighted_log_mass','canonical_case_mass','canonical_case_log_mass']


def values(row,example):
    target=example['target_answer'];spellings={target,target[:1].upper()+target[1:]}
    case=logsumexp([sum(v['logps']) for v in row['answer_variants'] if spellings & set(v['aliases'])])
    return dict(first_probability=row['first_probability'],first_log_probability=row['primary_log_probability'],
        weighted_mass=math.exp(row['variant_log_weighted_mass']),weighted_log_mass=row['variant_log_weighted_mass'],
        unweighted_mass=math.exp(row['variant_log_mass']),unweighted_log_mass=row['variant_log_mass'],
        canonical_case_mass=math.exp(case),canonical_case_log_mass=case)


def analyze(path,manifest,output):
    output.mkdir(parents=True,exist_ok=True)
    m=json.loads(manifest.read_text());cfg=json.loads((path/'config.json').read_text())
    assert json.loads((path/'audit.json').read_text())['status']=='passed'
    assert cfg['manifest_sha256']==hashlib.sha256(manifest.read_bytes()).hexdigest()
    examples={e['question_id']:e for e in m['examples']}
    rows={};converted={};timing={k:0. for k in ['teacher_seconds','generation_seconds','variant_seconds']};peak=0
    for line in (path/'conditions.jsonl').open():
        r=json.loads(line);key=r['question_id'],r['layer'],tuple(r['kept_visual_tokens'])
        assert key not in rows;rows[key]=r;converted[key]=values(r,examples[r['question_id']])
        for k in timing:timing[k]+=r[k]
        peak=max(peak,r['peak_allocated_bytes'])
    groups=[];events=[]
    for q,e in examples.items():
        for layer in cfg['layers']:
            for g in e['groups']:
                tokens=tuple(sorted(g['tokens']))
                lookup={s:converted[qq,ll,s] for qq,ll,s in rows if qq==q and ll==layer and set(s)<=set(tokens)}
                assert len(lookup)==16
                eff={metric:effects({s:v[metric] for s,v in lookup.items()},tokens) for metric in METRICS}
                score={s:rows[q,layer,s]['textvqa_score'] for s in lookup};flags=decoded_flags(score,tokens)
                first=eff['first_probability'];historical=first['max_abs_single_gain']<.01 and first['gain']>.05 and first['excess']>.02
                record=dict(question_id=q,image_id=e['image_id'],layer=layer,kind=g['kind'],repeat=g['repeat'],
                    tokens=list(tokens),effects=eff,**flags,historical_first_event=historical,
                    joint_score=score[tokens],empty_score=score[()],singleton_scores=[score[(i,)] for i in tokens])
                groups.append(record)
                if historical or flags['decoded_complementarity'] or flags['joint_beats_every_proper']:
                    events.append(dict(**record,target_answer=e['target_answer'],prompt=e['prompt'],
                        numerically_prespecified=q in m.get('joint_pilot',{}).get('numerical_ids',[]),
                        conditions=[dict(tokens=list(s),score=score[s],generated_text=rows[q,layer,s]['generated_text'],metrics=lookup[s]) for s in sorted(lookup,key=lambda s:(len(s),s))]))
    summaries=[];ids=list(examples)
    weights=np.random.default_rng(2026111708).multinomial(len(ids),np.full(len(ids),1/len(ids)),size=5000)/len(ids)
    for layer in cfg['layers']:
        for kind in ['uniform','diverse','question_top']:
            gs=[g for g in groups if g['layer']==layer and g['kind']==kind];ms={}
            for metric in METRICS:
                ms[metric]={}
                for effect in ['gain','excess','four_way']:
                    a=np.array([np.mean([g['effects'][metric][effect] for g in gs if g['question_id']==q]) for q in ids])
                    lo,hi=np.quantile(weights@a,[.025,.975]);ms[metric][effect]=dict(mean=float(a.mean()),ci95=[float(lo),float(hi)])
            summaries.append(dict(layer=layer,kind=kind,groups=len(gs),images=len(ids),metrics=ms,
                events={name:dict(groups=sum(g[name] for g in gs),images=len({g['image_id'] for g in gs if g[name]}))
                        for name in ['decoded_complementarity','joint_beats_every_proper','historical_first_event']}))
    (output/'groups.jsonl').write_text(''.join(json.dumps(g)+'\n' for g in groups))
    (output/'events.json').write_text(json.dumps(events,indent=2)+'\n')
    report=dict(status='passed',images=len(examples),conditions=len(rows),groups=len(groups),layers=cfg['layers'],
        summaries=summaries,timing=timing,load_seconds=cfg['load_seconds'],peak_allocated_gib=peak/2**30,
        event_counts={name:dict(groups=sum(g[name] for g in groups),images=len({g['image_id'] for g in groups if g[name]}))
                      for name in ['decoded_complementarity','joint_beats_every_proper','historical_first_event']},
        note='Exploratory calibration on previously explored images. Probability/log functional interactions, not PID/shared information. Image-level pointwise intervals. No interpretation of rare events without numerical/content checks.',
        manifest_sha256=cfg['manifest_sha256'],conditions_sha256=hashlib.sha256((path/'conditions.jsonl').read_bytes()).hexdigest())
    (output/'analysis.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='summaries'},indent=2))


def main():
    p=argparse.ArgumentParser();p.add_argument('results',type=Path);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    analyze(a.results,a.manifest,a.output)


if __name__=='__main__':main()
