"""Minimal subsets and matched precision diagnostics; no selected-case inference."""
import argparse
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'experiments/joint_coding'))
from analyze import values,METRICS
from effects import effects,decoded_flags


def all_subsets(tokens):
    return [s for size in range(len(tokens)+1) for s in combinations(sorted(tokens),size)]


def subset_contrasts(metrics,tokens):
    ss=all_subsets(tokens);empty=metrics[()];single=[metrics[(i,)]-empty for i in tokens]
    return dict(gain=metrics[tuple(tokens)]-empty,single_gains=single,
        excess=metrics[tuple(tokens)]-empty-sum(single),
        full_order=sum((-1)**(len(tokens)-len(s))*metrics[s] for s in ss))


def summarize_group(rows,example,group):
    tokens=tuple(sorted(group['tokens']));ss=all_subsets(tokens)
    data={s:rows[example['question_id'],s] for s in ss}
    metrics={s:values(r,example) for s,r in data.items()}
    scores={s:r['textvqa_score'] for s,r in data.items()};base=scores[()];joint=scores[tokens]
    improving=[s for s in ss if s and scores[s]>base]
    matching=[s for s in ss if s and scores[s]>=joint] if joint>base else []
    minimal=[s for s in improving if not any(scores[p]>base for p in all_subsets(s) if p!=s)]
    def condition(s):
        r=data[s]
        return dict(tokens=list(s),generated_text=r['generated_text'],score=r['textvqa_score'],metrics=metrics[s])
    return dict(question_id=example['question_id'],image_id=example['image_id'],target_answer=example['target_answer'],
        kind=group['kind'],repeat=group['repeat'],tokens=list(tokens),
        empty_score=base,joint_score=joint,**decoded_flags(scores,tokens),
        min_size_improving=min(map(len,improving)) if improving else None,
        min_size_matching_quartet=min(map(len,matching)) if matching else None,
        minimum_size_improving_subsets=[list(s) for s in improving if len(s)==min(map(len,improving))] if improving else [],
        inclusion_minimal_subsets=[dict(**condition(s),contrasts={m:subset_contrasts({p:metrics[p][m] for p in all_subsets(s)},s) for m in METRICS}) for s in minimal],
        quartet_effects={m:effects({s:metrics[s][m] for s in ss},tokens) for m in METRICS},
        conditions=[condition(s) for s in ss])


def load_rows(path,ids):
    out={}
    for line in path.open():
        r=json.loads(line)
        if r['question_id'] in ids and r['layer']==0:
            key=r['question_id'],tuple(r['kept_visual_tokens'])
            assert key not in out;out[key]=r
    return out


def export(path,manifest,output):
    m=json.loads(manifest.read_text());ids={e['question_id'] for e in m['examples']}
    rows=load_rows(path,ids);gs=[]
    for e in m['examples']:
        for g in e['groups']:gs.append(summarize_group(rows,e,g))
    assert len(gs)==24
    output.mkdir(parents=True,exist_ok=True)
    report=dict(status='passed',images=4,groups=24,conditions=len(rows),groups_data=gs,
        note='Outcome-selected diagnostics; minimum subsets chosen using existing decoded scores, not independent confirmation. All qualifying inclusion-minimal subsets retained.',
        raw_conditions_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (output/'minimal_subsets.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    return report,rows


def compare(run,manifest,original):
    m=json.loads(manifest.read_text());profiles={};rows={}
    profiles['fp16-flash'],rows['fp16-flash']=export(original,manifest,run/'analysis-fp16-flash')
    for p in ['fp16-eager','fp32-eager']:
        path=run/p
        assert json.loads((path/'audit.json').read_text())['status']=='passed'
        assert json.loads((path/'config.json').read_text())['manifest_sha256']==hashlib.sha256(manifest.read_bytes()).hexdigest()
        profiles[p],rows[p]=export(path/'conditions.jsonl',manifest,run/('analysis-'+p))
    assert rows['fp16-flash'].keys()==rows['fp16-eager'].keys()==rows['fp32-eager'].keys()
    maps={p:{(g['question_id'],g['kind'],g['repeat']):g for g in r['groups_data']} for p,r in profiles.items()}
    original_flags={key for key,g in maps['fp16-flash'].items() if g['decoded_complementarity']};assert len(original_flags)==8
    comparison=[]
    for key in sorted(maps['fp16-flash']):
        gs={p:maps[p][key] for p in maps};tokens=gs['fp16-flash']['tokens']
        fixed_minima=[tuple(s['tokens']) for s in gs['fp16-flash']['inclusion_minimal_subsets']]
        fixed=[]
        for subset in fixed_minima:
            result={}
            for profile in maps:
                raw=rows[profile];q=key[0];e=next(e for e in m['examples'] if e['question_id']==q)
                vs={s:values(raw[q,s],e) for s in all_subsets(subset)}
                result[profile]=dict(generated_text=raw[q,subset]['generated_text'],score=raw[q,subset]['textvqa_score'],
                    contrasts={metric:subset_contrasts({s:v[metric] for s,v in vs.items()},subset) for metric in METRICS})
            fixed.append(dict(tokens=list(subset),profiles=result))
        comparison.append(dict(question_id=key[0],kind=key[1],repeat=key[2],tokens=tokens,
            originally_flagged=key in original_flags,
            profile_summary={p:{k:g[k] for k in ['decoded_complementarity','joint_beats_every_proper','empty_score','joint_score','min_size_improving','min_size_matching_quartet','quartet_effects']} for p,g in gs.items()},
            original_minimal_subsets_fixed_across_profiles=fixed))
    timing={}
    for p in ['fp16-eager','fp32-eager']:
        timing[p]={k:sum(r[k] for r in rows[p].values()) for k in ['teacher_seconds','generation_seconds','variant_seconds']}
        timing[p]['peak_allocated_gib']=max(r['peak_allocated_bytes'] for r in rows[p].values())/2**30
    result=dict(status='passed',images=4,groups=24,original_flags=8,
        original_flag_survival={p:sum(maps[p][k]['decoded_complementarity'] for k in original_flags) for p in maps},
        all_group_flags={p:sum(g['decoded_complementarity'] for g in maps[p].values()) for p in maps},
        comparisons=comparison,timing=timing,
        note='Selected-case numerical diagnostics. No population frequency, bootstrap or confirmatory inference; all controls included. FP32 casts loaded weights. Original minimal subset IDs held fixed for matched precision contrasts.')
    (run/'comparison.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='comparisons'},indent=2))


def main():
    p=argparse.ArgumentParser();p.add_argument('--manifest',type=Path,required=True);p.add_argument('--original',type=Path,required=True)
    p.add_argument('--run',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.run:compare(a.run,a.manifest,a.original)
    else:
        assert a.output
        r,_=export(a.original,a.manifest,a.output)
        for g in r['groups_data']:
            if g['decoded_complementarity']:print(g['question_id'],g['kind'],g['repeat'],'min improving',g['min_size_improving'],'min matching',g['min_size_matching_quartet'])


if __name__=='__main__':main()
