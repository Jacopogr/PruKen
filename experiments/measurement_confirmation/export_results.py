"""Descriptive post-run diagnostics; the frozen primary analysis is unchanged."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import shutil
import numpy as np

METRICS=['first_probability','variant_log_weighted_mass','mean_reference_log_probability','variant_log_mass']


def main():
    p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(exist_ok=True,parents=True)
    m=json.loads((a.run/'manifest.json').read_text());analysis=json.loads((a.run/'analysis.json').read_text())
    es=m['examples'];ids=[e['question_id'] for e in es];byid={e['question_id']:e for e in es}
    selections=[json.loads(x) for x in (a.run/'oracle_selections.jsonl').read_text().splitlines()]
    assert len(selections)==4000 and len(ids)==len(set(ids))==200
    chosen={(r['question_id'],r['layer'],r['metric']):r for r in selections}
    controls={};candidates={};timing=Counter();max_prefill=0.;coverage=0;maxlen=0;variant_passes=0
    for line in (a.run/'results/conditions.jsonl').open():
        r=json.loads(line);n=len(r['kept_visual_tokens']);key=r['question_id'],r['layer']
        if n in [0,576]:controls[key,n]=r
        if n==4:candidates[key,tuple(r['kept_visual_tokens'])]=r
        max_prefill=max(max_prefill,r['first_prefill_vs_teacher_probability_error'])
        coverage+=r['free_running_reference_coverage']<1
        maxlen=max(maxlen,len(r['generated_token_ids']));variant_passes+=len(r['answer_variants'])
    # Full-retention output must be independent of the intervention boundary.
    for q in ids:
        first=controls[(q,0),576]
        for l in [8,16,24,28]:
            r=controls[(q,l),576]
            for field in METRICS+['generated_token_ids','textvqa_score']:
                assert first[field]==r[field],(q,l,field)
    oracle=[];strata=[];cases=[];policies=[];gaps=[]
    for layer in [0,8,16,24,28]:
        for flag in [None,True,False]:
            qs=[q for q in ids if flag is None or byid[q]['initial_boundary']==flag]
            baseline=[chosen[q,layer,'first_probability']['textvqa_score'] for q in qs]
            weighted=[chosen[q,layer,'variant_log_weighted_mass']['textvqa_score'] for q in qs]
            delta=np.array(weighted)-baseline
            strata.append(dict(layer=layer,stratum='all' if flag is None else 'boundary' if flag else 'other',images=len(qs),
                mean_score_difference=float(delta.mean()),improved=int((delta>0).sum()),same=int((delta==0).sum()),worse=int((delta<0).sum())))
        cs=[controls[(q,layer),576]['textvqa_score'] for q in ids]
        empty=[controls[(q,layer),0]['textvqa_score'] for q in ids]
        best=[max(candidates[(q,layer),tuple(sorted(g['tokens']))]['textvqa_score'] for g in byid[q]['groups']) for q in ids]
        oracle.append(dict(layer=layer,full_score=float(np.mean(cs)),empty_score=float(np.mean(empty)),
            best_available_candidate_score=float(np.mean(best)),
            selectors={metric:dict(mean_score=float(np.mean([chosen[q,layer,metric]['textvqa_score'] for q in ids])),
                selected_kinds=dict(Counter(chosen[q,layer,metric]['kind'] for q in ids))) for metric in METRICS},
            all_six_candidates_score_tied=sum(len({candidates[(q,layer),tuple(sorted(g['tokens']))]['textvqa_score'] for g in byid[q]['groups']})==1 for q in ids),
            changed_group_first_vs_weighted=sum(chosen[q,layer,METRICS[0]]['tokens']!=chosen[q,layer,METRICS[1]]['tokens'] for q in ids)))
        for kind in ['uniform','diverse','question_top']:
            scores=[np.mean([candidates[(q,layer),tuple(sorted(g['tokens']))]['textvqa_score'] for g in byid[q]['groups'] if g['kind']==kind]) for q in ids]
            policies.append(dict(layer=layer,kind=kind,mean_score=float(np.mean(scores)),gain_vs_empty=float(np.mean(np.array(scores)-empty))))
        for q in ids:
            first=chosen[q,layer,'first_probability'];weighted=chosen[q,layer,'variant_log_weighted_mass']
            cs=[candidates[(q,layer),tuple(sorted(g['tokens']))] for g in byid[q]['groups']]
            margin={metric:sorted([r[metric] for r in cs],reverse=True)[0]-sorted([r[metric] for r in cs],reverse=True)[1] for metric in METRICS}
            gaps.append(dict(question_id=q,layer=layer,margins=margin))
            if layer==0 and first['textvqa_score']!=weighted['textvqa_score']:
                e=byid[q]
                cases.append(dict(question_id=q,image_id=e['image_id'],initial_boundary=e['initial_boundary'],
                    target_answer=e['target_answer'],reference_answers=e['reference_answers'],prompt=e['prompt'],
                    first=first,weighted=weighted,margin=margin))
    assert len(cases)==analysis['primary']['improved']+analysis['primary']['worse']
    summary=dict(note='Post-run descriptive diagnostics, secondary/exploratory; primary analysis unchanged.',
        oracle_scores=oracle,strata=strata,policy_scores=policies,primary_changed_score_cases=cases,
        complete_full_retention_invariance=True,max_prefill_parallel_probability_error=max_prefill,
        incomplete_generated_prefix_conditions=coverage,max_generated_tokens=maxlen,variant_passes=variant_passes,
        natural_stratum_counts=dict(Counter('boundary' if e['initial_boundary'] else 'other' for e in es)),
        variant_counts=dict(mean=float(np.mean([len(e['answer_variants']) for e in es])),max=max(len(e['answer_variants']) for e in es)),
        timing=analysis['timing'],measured_seconds_per_image=sum(analysis['timing'].values())/200,
        linear_500_hours=sum(analysis['timing'].values())/200*500/3600)
    for name,value in [('diagnostics.json',summary),('selection_margins.json',gaps)]:
        (a.output/name).write_text(json.dumps(value,indent=2)+'\n')
    selected=[]
    for e in es:
        for layer in [0,8,16,24,28]:
            rs=[controls[(e['question_id'],layer),n] for n in [0,576]]
            rs += [candidates[(e['question_id'],layer),tuple(sorted(g['tokens']))] for g in e['groups']]
            for r in rs:
                selected.append({k:r[k] for k in ['question_id','layer','image_id','initial_boundary','target_answer','generated_text','textvqa_score',
                    'first_probability','mean_reference_log_probability','variant_log_mass','variant_log_weighted_mass','answer_variants']}
                    |dict(kept_visual_tokens=r['kept_visual_tokens'] if len(r['kept_visual_tokens'])<576 else 'full'))
    (a.output/'selected_answers.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in selected))
    for src,name in [(a.run/'analysis.json','analysis.json'),(a.run/'oracle_selections.jsonl','oracle_selections.jsonl'),
                     (a.run/'environment.txt','environment.txt'),(a.run/'source-hashes.json','source-hashes.json')]:shutil.copyfile(src,a.output/name)
    for name in ['audit.json','complete.json','config.json','validations.json']:shutil.copyfile(a.run/'results'/name,a.output/name)
    (a.output/'provenance.json').write_text(json.dumps(dict(run=str(a.run),
        raw_sha256={str(p.relative_to(a.run)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [a.run/'manifest.json',a.run/'results/conditions.jsonl']},
        export_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2)+'\n')
    plot(analysis,summary,a.output)
    paths=sorted(p for p in a.output.iterdir() if p.is_file() and p.name!='SHA256SUMS')
    (a.output/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in paths))
    print(json.dumps({k:v for k,v in summary.items() if k!='primary_changed_score_cases'},indent=2))


def plot(analysis,summary,out):
    os.environ.setdefault('MPLCONFIGDIR',str(Path('/tmp/pruken-confirmation-mpl')))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for metric,label in [('variant_log_weighted_mass','Weighted answer variants'),('mean_reference_log_probability','Canonical mean log likelihood'),('variant_log_mass','Unweighted answer variants')]:
        rows=[r for r in analysis['comparisons'] if r['metric']==metric]
        x=[r['layer'] for r in rows];y=[100*r['mean_score_difference'] for r in rows]
        line,=axes[0].plot(x,y,'o-',label=label)
        axes[0].fill_between(x,[100*r['ci95'][0] for r in rows],[100*r['ci95'][1] for r in rows],color=line.get_color(),alpha=.12)
    axes[0].axhline(0,color='gray',lw=.7);axes[0].set_ylabel('Selected-answer score difference (pp)')
    axes[0].set_xlabel('Intervention boundary');axes[0].set_xticks([0,8,16,24,28]);axes[0].legend(fontsize=8)
    axes[0].set_title('Relative to first-token selection\nBoundary 0 weighted comparison is primary',fontsize=10)
    rows=summary['oracle_scores'];labels=['First token','Weighted variants','Best of six','Full model']
    vals=[rows[0]['selectors']['first_probability']['mean_score'],rows[0]['selectors']['variant_log_weighted_mass']['mean_score'],rows[0]['best_available_candidate_score'],rows[0]['full_score']]
    axes[1].bar(labels,np.array(vals)*100,color=['#4c78a8','#f58518','#999999','#54a24b']);axes[1].set_ylabel('Mean official TextVQA score (%)');axes[1].tick_params(axis='x',labelrotation=18)
    axes[1].set_title('Boundary 0, 200 fresh images\nSelectors use ground-truth references',fontsize=10)
    fig.tight_layout()
    for ext in ['png','pdf','svg']:fig.savefig(out/f'oracle_comparison.{ext}',dpi=180)
    plt.close(fig)


if __name__=='__main__':main()
