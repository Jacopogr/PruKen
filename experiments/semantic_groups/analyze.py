"""Matched semantic-criterion summaries, image bootstrap and fixed event cases."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import statistics

import numpy as np

KINDS=['uniform','local_2x2','similar','diverse','question_top','question_diverse','same_word']
METRICS=['joint_gain','additive_excess','abs_four_way','pure_four_way','log_four_way','log_joint_gain']


def padding_support(tokens,width,height):
    side=max(width,height);ox=(side-width)//2;oy=(side-height)//2
    result=[]
    for token in tokens:
        x0=(token%24)*side/24-ox;y0=(token//24)*side/24-oy
        x1=x0+side/24;y1=y0+side/24
        cx=(x0+x1)/2;cy=(y0+y1)/2
        result.append(dict(token=token,center_in_padding=not(0<=cx<width and 0<=cy<height),
            entirely_in_padding=x1<=0 or y1<=0 or x0>=width or y0>=height))
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();r=a.run/'results';a.output.mkdir(exist_ok=True,parents=True)
    done=json.loads((r/'complete.json').read_text());assert done['conditions']==181200 and done['groups']==12890
    assert json.loads((r/'audit.json').read_text())['status']=='passed'
    m=json.loads((a.run/'manifest.json').read_text());examples={e['question_id']:e for e in m['examples']}
    root=Path(__file__).resolve().parents[2]
    annotations={e['question_id']:e for e in json.loads((root/'artifacts/TextVQA_0.5.1_val.json').read_text())['data']}
    eligible={e['question_id'] for e in m['examples'] if e['same_word_eligible']};assert len(eligible)==89
    groups=[json.loads(x) for x in (r/'groups.jsonl').read_text().splitlines()]
    events=[g for g in groups if g['low_singletons_high_joint']]
    event_ids={g['question_id'] for g in events}
    logs={};cases=[];seconds=0.;peak=0;count=0
    for line in (r/'conditions.jsonl').open():
        c=json.loads(line);tokens=tuple(c['kept_visual_tokens']);key=c['question_id'],c['layer'],tokens
        if len(tokens) in [0,4]:logs[key]=c['log_probability']
        if c['question_id'] in event_ids and c['layer']==0:
            sets=[set(g['tokens']) for g in events if g['question_id']==c['question_id']]
            if len(tokens)==576 or any(set(tokens)<=s for s in sets):cases.append(c)
        seconds+=c['seconds'];peak=max(peak,c['peak_allocated_bytes']);count+=1
    assert count==done['conditions']
    for g in groups:
        g['abs_four_way']=abs(g['pure_four_way']);g['log_four_way']=g['log_probability_four_way']
        g['log_joint_gain']=logs[g['question_id'],g['layer'],tuple(g['tokens'])]-logs[g['question_id'],g['layer'],()]
    rows=[];contrasts=[];bands=[]
    for scope in ['all200','word_eligible89']:
        selected=[g for g in groups if scope=='all200' or g['question_id'] in eligible]
        images=sorted({g['image_id'] for g in selected})
        assert len(images)==(199 if scope=='all200' else 89)
        kinds=KINDS[:-1] if scope=='all200' else KINDS
        seed=2026111604
        weights=np.random.default_rng(seed).multinomial(len(images),np.full(len(images),1/len(images)),size=5000)/len(images)
        arrays={}
        for k in done['layers']:
            for kind in kinds:
                s=[g for g in selected if g['layer']==k and g['kind']==kind]
                cluster=defaultdict(list)
                for g in s:cluster[g['image_id']].append(g)
                assert set(cluster)==set(images)
                X=np.array([[statistics.mean(g[metric] for g in cluster[im]) for metric in METRICS] for im in images])
                arrays[k,kind]=X
                low,high=np.quantile(weights@X,[.025,.975],axis=0)
                active=[g for g in s if g['low_singletons_high_joint']]
                rows.append(dict(scope=scope,layer=k,kind=kind,groups=len(s),images=len(images),
                    metrics={metric:dict(mean=float(X[:,i].mean()),ci95=[float(low[i]),float(high[i])]) for i,metric in enumerate(METRICS)},
                    low_singletons_high_joint=dict(groups=len(active),images=len({g['image_id'] for g in active})),
                    low_all_proper_high_joint=sum(g['low_all_proper_high_joint'] for g in s),
                    useful_excess_groups=sum(g['joint_gain']>.05 and g['additive_excess']>.02 for g in s)))
            for kind in kinds[1:]:
                D=arrays[k,kind]-arrays[k,'uniform'];lo,hi=np.quantile(weights@D,[.025,.975],axis=0)
                contrasts.append(dict(scope=scope,layer=k,comparison=kind+'-uniform',metrics={metric:dict(
                    mean=float(D[:,i].mean()),ci95=[float(lo[i]),float(hi[i])]) for i,metric in enumerate(METRICS)}))
            for kind in ['question_top','question_diverse']:
                for repeat in [0,1]:
                    s=[]
                    for g in selected:
                        if g['layer']==k and g['kind']==kind:
                            candidate=next(x for x in examples[g['question_id']]['groups'] if x['kind']==kind and x['tokens']==g['tokens'])
                            if candidate['repeat']==repeat:s.append(g)
                    cluster=defaultdict(list)
                    for g in s:cluster[g['image_id']].append(g)
                    bands.append(dict(scope=scope,layer=k,kind=kind,repeat=repeat,groups=len(s),
                        metrics={metric:statistics.mean(statistics.mean(g[metric] for g in cluster[im]) for im in images) for metric in METRICS},
                        event_groups=sum(g['low_singletons_high_joint'] for g in s)))
    event_records=[]
    for g in events:
        e=examples[g['question_id']]
        dims=annotations[g['question_id']]
        event_records.append(dict(**g,target_answer=e['target_answer'],prompt=e['prompt'],same_word_eligible=e['same_word_eligible'],
            padding_support=padding_support(g['tokens'],dims['image_width'],dims['image_height']),
            candidate=next(x for x in e['groups'] if x['kind']==g['kind'] and x['tokens']==g['tokens'])))
    geometry=[]
    for scope in ['all200','word_eligible89']:
        for kind in KINDS:
            if scope=='all200' and kind=='same_word':continue
            cluster=defaultdict(list)
            for g in groups:
                if g['layer']!=0 or g['kind']!=kind or (scope=='word_eligible89' and g['question_id'] not in eligible):continue
                dims=annotations[g['question_id']]
                support=padding_support(g['tokens'],dims['image_width'],dims['image_height'])
                cluster[g['image_id']].append(sum(x['center_in_padding'] for x in support)/4)
            geometry.append(dict(scope=scope,kind=kind,mean_padding_center_fraction=statistics.mean(statistics.mean(v) for v in cluster.values())))
    report=dict(run=str(a.run),rows=rows,contrasts=contrasts,bands=bands,events=event_records,geometry=geometry,
        bootstrap=5000,seed=2026111604,method='Average within image; equal image weights; paired image-cluster percentile CIs, pointwise/exploratory, no multiplicity correction; condition on selected candidates.',
        timing=dict(suffix_seconds=seconds,peak_allocated_gib=peak/2**30,load_seconds=json.loads((r/'config.json').read_text())['load_seconds'],
            selection_load_seconds=m['semantic_selection']['load_seconds'],selection_seconds=sum(m['semantic_selection']['selection_seconds'])),
        hashes={str(p.relative_to(a.run)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [a.run/'manifest.json',r/'groups.jsonl',r/'conditions.jsonl',r/'config.json']})
    (a.output/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
    (a.output/'event_conditions.json').write_text(json.dumps(cases,indent=2)+'\n')
    for row in rows:
        if row['layer']==0:print(row['scope'],row['kind'],*[round(row['metrics'][x]['mean']*100,4) for x in ['joint_gain','additive_excess']])
    print('Events:',len(events),'on',len(event_ids),'questions; strict events:',sum(g['low_all_proper_high_joint'] for g in groups))
    print('Timing:',report['timing'])


if __name__=='__main__':main()
