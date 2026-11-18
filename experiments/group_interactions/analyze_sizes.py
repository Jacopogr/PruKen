"""Matched subset-size analysis; equal image weights and paired cluster bootstrap."""
import argparse
from collections import defaultdict
import csv
import hashlib
from itertools import combinations
import json
from pathlib import Path
import statistics

import numpy as np


def subset_metrics(tokens, values):
    """All subsets at each size, averaged within their fixed parent quartet."""
    group=tuple(sorted(tokens));f0,l0=values[()]
    out=[]
    for n in range(1,5):
        gain=[];excess=[];pure=[];loggain=[];logexcess=[];logpure=[]
        for s in combinations(group,n):
            f,l=values[s]
            g=f-f0;e=g-sum(values[(i,)][0]-f0 for i in s)
            h=sum((-1)**(n-len(t))*values[t][0] for m in range(n+1) for t in combinations(s,m))
            lg=l-l0;le=lg-sum(values[(i,)][1]-l0 for i in s)
            lh=sum((-1)**(n-len(t))*values[t][1] for m in range(n+1) for t in combinations(s,m))
            gain.append(g);excess.append(e);pure.append(h)
            loggain.append(lg);logexcess.append(le);logpure.append(lh)
        out.append(dict(size=n,subset_count=len(gain),gain=statistics.mean(gain),
            excess=statistics.mean(excess),abs_excess=statistics.mean(abs(x) for x in excess),
            pure=statistics.mean(pure),abs_pure=statistics.mean(abs(x) for x in pure),
            log_gain=statistics.mean(loggain),log_excess=statistics.mean(logexcess),
            abs_log_excess=statistics.mean(abs(x) for x in logexcess),
            log_pure=statistics.mean(logpure),abs_log_pure=statistics.mean(abs(x) for x in logpure)))
    return out

METRICS=['gain','excess','abs_excess','pure','abs_pure','log_gain','log_excess','abs_log_excess','log_pure','abs_log_pure']

def main():
    p=argparse.ArgumentParser();p.add_argument('results',type=Path);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--bootstrap',type=int,default=5000);p.add_argument('--seed',type=int,default=20261116)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    done=json.loads((a.results/'complete.json').read_text());audit=json.loads((a.results/'audit.json').read_text())
    assert done['status']==audit['status']=='passed' and done['conditions']==122000
    groups=[json.loads(x) for x in (a.results/'groups.jsonl').read_text().splitlines()]
    condition=defaultdict(dict)
    with (a.results/'conditions.jsonl').open() as f:
        for line in f:
            x=json.loads(line)
            condition[x['question_id'],x['layer']][tuple(x['kept_visual_tokens'])]=(x['probability'],x['log_probability'])
    per_group=[]
    for g in groups:
        metrics=subset_metrics(g['tokens'],condition[g['question_id'],g['layer']])
        assert abs(metrics[3]['gain']-g['joint_gain'])<1e-10
        assert abs(metrics[3]['excess']-g['additive_excess'])<1e-10
        assert abs(metrics[3]['pure']-g['pure_four_way'])<1e-10
        for x in metrics:
            per_group.append(dict(question_id=g['question_id'],image_id=g['image_id'],layer=g['layer'],kind=g['kind'],tokens=g['tokens'],**x))
    images=sorted({x['image_id'] for x in groups});assert len(images)==199
    rng=np.random.default_rng(a.seed)
    weights=rng.multinomial(len(images),np.full(len(images),1/len(images)),size=a.bootstrap)/len(images)
    image_arrays={};rows=[]
    for k in done['layers']:
      for kind in ['all','local_2x2','separated']:
       for n in range(1,5):
        r=[x for x in per_group if x['layer']==k and x['size']==n and (kind=='all' or x['kind']==kind)]
        clusters=defaultdict(list)
        for x in r:clusters[x['image_id']].append(x)
        X=np.array([[statistics.mean(x[m] for x in clusters[image]) for m in METRICS] for image in images])
        image_arrays[k,kind,n]=X
        B=weights@X;lo,hi=np.quantile(B,[.025,.975],axis=0)
        metrics={m:dict(mean=float(X[:,i].mean()),ci95=[float(lo[i]),float(hi[i])]) for i,m in enumerate(METRICS)}
        rows.append(dict(layer=k,kind=kind,size=n,images=len(images),parent_groups=len(r),
                         subset_evaluations=sum(x['subset_count'] for x in r),metrics=metrics))
    contrasts=[]
    for kind in ['all','local_2x2','separated']:
      for metric in ['abs_excess','abs_pure','gain','log_gain']:
        idx=METRICS.index(metric)
        for start,end in [(0,8),(0,16),(0,24),(0,28)]:
            d=image_arrays[end,kind,4][:,idx]-image_arrays[start,kind,4][:,idx]
            ci=np.quantile(weights@d,[.025,.975])
            contrasts.append(dict(kind=kind,metric=metric,comparison=f'layer{end}-layer{start}',mean=float(d.mean()),ci95=ci.tolist()))
    contrasts_geometry=[]
    for k in done['layers']:
        idx=METRICS.index('abs_pure');d=image_arrays[k,'local_2x2',4][:,idx]-image_arrays[k,'separated',4][:,idx]
        contrasts_geometry.append(dict(layer=k,metric='abs_pure',comparison='local-separated',mean=float(d.mean()),ci95=np.quantile(weights@d,[.025,.975]).tolist()))
    frequencies=[];sensitivity=[];scales=[];concentration=[];distributions=[]
    for k in done['layers']:
        r=[x for x in groups if x['layer']==k]
        flags={'abs_h4_gt_0.1pp':lambda x:abs(x['pure_four_way'])>.001,
               'abs_h4_gt_1pp':lambda x:abs(x['pure_four_way'])>.01,
               'abs_h4_gt_2pp':lambda x:abs(x['pure_four_way'])>.02,
               'positive_excess_gt_2pp_joint_gt_5pp':lambda x:x['additive_excess']>.02 and x['joint_gain']>.05,
               'original_low_singletons_high_joint':lambda x:x['low_singletons_high_joint'],
               'original_low_all_proper_high_joint':lambda x:x['low_all_proper_high_joint']}
        for name,flag in flags.items():
            active=[x for x in r if flag(x)]
            image_props=np.array([statistics.mean(float(flag(x)) for x in r if x['image_id']==image) for image in images])
            # All-zero cluster bootstrap CIs would misleadingly imply zero population prevalence.
            ci=None if not active or len(active)==len(r) else np.quantile(weights@image_props,[.025,.975]).tolist()
            frequencies.append(dict(layer=k,event=name,groups=len(active),total_groups=len(r),
                images=len({x['image_id'] for x in active}),total_images=len(images),
                image_weighted_group_fraction=float(image_props.mean()),ci95=ci,
                ci_note='Not estimated for all-zero/all-one events; zero observed is not zero population prevalence' if ci is None else 'Pointwise image-cluster bootstrap interval'))
        for eps in [.005,.01,.02,.05]:
            eligible=[x for x in r if max(abs(s) for s in x['singleton_gains'])<eps]
            active=[x for x in eligible if x['joint_gain']>.05 and x['additive_excess']>.02]
            sensitivity.append(dict(layer=k,singleton_epsilon_pp=100*eps,eligible_groups=len(eligible),
                events=len(active),images=len({x['image_id'] for x in active}),
                note='Post-hoc descriptive sensitivity; original criterion remains epsilon=1pp'))
        relevant=[x for x in r if abs(x['pure_four_way'])>.001]
        scales.append(dict(layer=k,relevance_filter='abs probability H4 > 0.1pp (post-hoc descriptive)',count=len(relevant),
            sign_agree=int(sum(np.sign(x['pure_four_way'])==np.sign(x['log_probability_four_way']) for x in relevant)),
            sign_disagree=int(sum(np.sign(x['pure_four_way'])!=np.sign(x['log_probability_four_way']) for x in relevant))))
        mags=sorted([abs(x['pure_four_way']) for x in r],reverse=True);total=sum(mags)
        concentration.append(dict(layer=k,top1_fraction_abs_h4=mags[0]/total,top16_fraction_abs_h4=sum(mags[:16])/total))
        distributions.append(dict(layer=k,quantiles_abs_h4_pp={str(q):float(np.quantile(mags,q)*100) for q in [.5,.9,.95,.99,1.]}))
    result=dict(source_job='530826.hpc3-head1.unitn.it',ocr=False,questions=200,images=199,distinct_parent_groups=1600,
        weighting='Average all subsets within size and parent quartet, then average quartets/questions within each image, then weight 199 images equally; do not select best subsets.',
        bootstrap=dict(replicates=a.bootstrap,seed=a.seed,unit='image',method='Paired multinomial image-cluster percentile bootstrap',intervals='95% pointwise exploratory intervals, no multiple-comparison correction; sampled candidate groups fixed'),
        units='Probability effects are fractions (multiply by 100 for probability points); log effects in natural-log units.',
        size_rows=rows,paired_depth_contrasts=contrasts,geometry_contrasts=contrasts_geometry,
        frequencies=frequencies,sensitivity=sensitivity,scale_agreement=scales,concentration=concentration,distributions=distributions,
        limitations=['Exploration on one fixed 200-question sample, not held-out confirmation',
          'No CI here estimates numerical error, within-image alternative-group sampling or validity of the intervention',
          'Increasing absolute high-order coefficients may reflect cancellation/precision; higher order is not automatically more useful',
          'Probability and log-probability are different response functions, not equivalent information estimators'],
        raw_hashes={name:hashlib.sha256((a.results/name).read_bytes()).hexdigest() for name in ['conditions.jsonl','groups.jsonl','config.json']})
    (a.output/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    with (a.output/'size_metrics.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['layer','kind','size','metric','image_weighted_mean','ci95_low','ci95_high'])
        for r in rows:
            for metric,v in r['metrics'].items():w.writerow([r['layer'],r['kind'],r['size'],metric,v['mean'],*v['ci95']])
    with (a.output/'group_size_metrics.jsonl').open('w') as f:
        for x in per_group:f.write(json.dumps(x)+'\n')
    print('Analyzed matched subset sizes 1–4; 199 image clusters; saved',a.output,flush=True)
    # Standard plotting dependency, isolated from the inference environment.
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
    colors=['#3366aa','#2b9c77','#db9b28','#c34d64']
    fig,axes=plt.subplots(1,3,figsize=(13,4),layout='constrained')
    for n,color in zip(range(1,5),colors):
        rr=[x for x in rows if x['kind']=='all' and x['size']==n]
        for ax,metric,title in [(axes[0],'gain','Joint gain over empty visual set'),(axes[1],'excess','Excess over singleton additivity'),(axes[2],'abs_pure','Magnitude of order-n coefficient')]:
            scale=100.;xx=[x['layer'] for x in rr];yy=np.array([x['metrics'][metric]['mean']*scale for x in rr]);ci=np.array([x['metrics'][metric]['ci95'] for x in rr])*scale
            ax.plot(xx,yy,'o-',color=color,label=f'{n} token'+('s' if n>1 else ''));ax.fill_between(xx,ci[:,0],ci[:,1],color=color,alpha=.12)
            ax.set(title=title,xlabel='Boundary before decoder layer',ylabel='Probability points');ax.set_xticks([0,8,16,24,28]);ax.axhline(0,color='grey',linewidth=.6)
    axes[0].legend(fontsize=8);fig.suptitle('Matched no-OCR subsets: equal image weights, pointwise 95% cluster intervals')
    for suffix in ['png','svg','pdf']:fig.savefig(a.output/f'size_depth.{suffix}',dpi=180)
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for k,color in zip(done['layers'],['#253d82','#238b8d','#73a942','#d79927','#be5263']):
        vals=np.sort(np.array([abs(x['pure_four_way'])*100 for x in groups if x['layer']==k]));surv=1-np.arange(len(vals))/len(vals)
        axes[0].step(np.maximum(vals,1e-10),surv,where='post',label=f'Layer {k}',color=color)
    axes[0].set(xscale='log',yscale='log',xlabel='|H4| (probability points; display floor 1e-10)',ylabel='Fraction of group/depth observations ≥ x',title='Fourth-order magnitude distribution');axes[0].legend(fontsize=8)
    for k,color in zip(done['layers'],['#253d82','#238b8d','#73a942','#d79927','#be5263']):
        rr=[x for x in sensitivity if x['layer']==k];axes[1].plot([x['singleton_epsilon_pp'] for x in rr],[x['events'] for x in rr],'o-',label=f'Layer {k}',color=color)
    axes[1].set(xlabel='Allowed singleton magnitude (pp)',ylabel='Observed groups meeting joint/excess criteria',title='Post-hoc sensitivity; original cutoff = 1 pp');axes[1].axvline(1,color='grey',linestyle='--',linewidth=.8)
    for suffix in ['png','svg','pdf']:fig.savefig(a.output/f'distribution_sensitivity.{suffix}',dpi=180)
    plt.close(fig)

if __name__=='__main__':main()
