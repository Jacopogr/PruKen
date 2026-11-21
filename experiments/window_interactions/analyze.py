"""Paired image-level analysis of verified, design-matched window interventions."""
import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

from design import LAYERS, SEED, candidates, contrasts, patches, retained
from prepare import DESIGN

DELTA = .01  # one percentage point of weighted answer mass
METRICS = ('weighted_mass', 'first_probability', 'textvqa_score')
PRIMARY = ('uniform', 2, 'weighted_mass')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(run, manifest, profile):
    cfg = json.loads((run/'config.json').read_text())
    m = json.loads(manifest.read_text())
    assert cfg['manifest_sha256'] == digest(manifest)
    assert cfg['layers'] == m['layers'] and cfg['mode']=='calibration'
    assert m['profile']==profile and cfg['variant_all_coalitions']
    audit = json.loads((run/'audit.json').read_text())
    assert audit['status']=='passed'
    units = defaultdict(dict)
    with (run/'conditions.jsonl').open() as stream:
        for line in stream:
            row = json.loads(line)
            table = units[row['image_id'],row['layer']]
            key = tuple(row['kept_visual_tokens'])
            assert key not in table
            table[key] = (math.exp(row['variant_log_weighted_mass']),row['first_probability'],row['textvqa_score'])
    assert audit['conditions']==sum(map(len,units.values()))
    assert len(units)==len(m['examples'])*len(m['layers'])
    for example in m['examples']:
        design = candidates(example['question_id'])
        assert design==example['window_design']
        for layer in m['layers']:
            table = units[example['image_id'],layer]
            assert set(table)==set(retained(design,layer,profile=='precision'))
    return m, units, cfg


def effects(table, context, group):
    baseline = np.asarray(table[patches(context)])
    gain = np.asarray(table[patches([*context,*group])])-baseline
    singles = np.asarray([table[patches([*context,w])] for w in group])-baseline
    excess = gain-singles.sum(axis=0)
    return gain, singles, excess


def extract(m, units):
    for e in m['examples']:
        for layer in m['layers']:
            table = units[e['image_id'],layer]
            for kind, repeat, ctx, group in contrasts(e['window_design'],layer):
                if m['profile']=='precision' and (len(group)!=2 or kind!='uniform'):
                    continue
                gain,singles,excess = effects(table,ctx,group)
                for i, metric in enumerate(METRICS):
                    yield dict(image=e['image_id'],question=e['question_id'],layer=layer,
                               kind=kind,repeat=repeat,size=len(group),metric=metric,
                               windows=','.join(map(str,group)),gain=gain[i],single=singles[:,i].mean(),
                               positive_single=np.maximum(0,singles[:,i]).mean(),
                               excess=excess[i],positive_excess=max(0,excess[i]),
                               over_delta=float(excess[i]>DELTA),
                               any_over_delta=float(excess[i]>DELTA),
                               decoded_event=float(gain[-1]>0 and max(singles[:,-1])<=0))


def write_csv(path, rows):
    with path.open('w',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows, output):
    # One value per image before bootstrapping. The same resamples are used
    # across layer, context, policy and metric.
    images = sorted({r['image'] for r in rows})
    weights = np.random.default_rng(SEED+1).multinomial(len(images),np.full(len(images),1/len(images)),size=10000)/len(images)
    cells = defaultdict(lambda: defaultdict(list))
    fields=('gain','single','positive_single','excess','positive_excess','over_delta','any_over_delta','decoded_event')
    for r in rows:
        cells[r['kind'],r['size'],r['metric'],r['layer']][r['image']].append([r[f] for f in fields])
    matrices={}
    summaries=[]
    for key, by_image in sorted(cells.items()):
        assert set(by_image)==set(images) and all(len(x)==2 for x in by_image.values())
        values=np.asarray([by_image[i] for i in images])
        matrix=values.mean(axis=1)
        # Fraction of images with at least one decoded event among two candidates.
        matrix[:,-2:]=values[:,:,-2:].max(axis=1)
        matrices[key]=matrix
        means=matrix.mean(axis=0)
        ci=np.quantile(weights@matrix,[.025,.975],axis=0)
        for j,f in enumerate(fields):
            summaries.append(dict(kind=key[0],size=key[1],metric=key[2],layer=key[3],
                                  statistic=f,mean=means[j],lo=ci[0,j],hi=ci[1,j]))
    write_csv(output/'curves.csv',summaries)
    comparisons=[]
    for kind in ('adjacent','context'):
        for (k,size,metric,layer), matrix in matrices.items():
            if kind==k:
                diff=matrix[:,3]-matrices['uniform',size,metric,layer][:,3]
                lo,hi=np.quantile(weights@diff,[.025,.975])
                comparisons.append(dict(kind=kind,metric=metric,layer=layer,
                                        mean_difference_in_excess=diff.mean(),lo=lo,hi=hi))
    write_csv(output/'paired_controls.csv',comparisons)
    # Joint simultaneous band for positive J and positive singleton gain,
    # both in probability units. Keep their dependence across layers.
    matrix=np.column_stack([matrices[(*PRIMARY,l)][:,j] for j in (4,2) for l in LAYERS])
    mean=matrix.mean(axis=0)
    width=float(np.quantile(np.abs(weights@matrix-mean).max(axis=1),.95))
    n=len(LAYERS)
    lo,hi=mean-width,mean+width
    band=[dict(layer=l,positive_excess=mean[i],excess_lo=lo[i],excess_hi=hi[i],
               positive_single=mean[n+i],single_lo=lo[n+i],single_hi=hi[n+i]) for i,l in enumerate(LAYERS)]
    horizon=None
    for i in range(1,n-1):
        if (max(lo[:i])>DELTA and max(hi[i:n])<DELTA and lo[n+i]>DELTA
                and np.all(np.ptp(matrix[:,i:n],axis=0)>0)):
            horizon=LAYERS[i]
            break
    write_csv(output/'simultaneous_band.csv',band)
    (output/'summary.json').write_text(json.dumps(dict(images=len(images),threshold=DELTA,
        simultaneous_half_width=width,earliest_supported_boundary=horizon),indent=2)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    for size in (2,4,8):
        for ax,stat in zip(axes,('gain','excess')):
            data=[r for r in summaries if (r['kind'],r['size'],r['metric'],r['statistic'])==
                  ('uniform',size,'weighted_mass',stat)]
            x=[r['layer'] for r in data]
            ax.plot(x,[100*r['mean'] for r in data],marker='o',label=f'{size} windows')
            ax.fill_between(x,[100*r['lo'] for r in data],[100*r['hi'] for r in data],alpha=.12)
    axes[0].plot(LAYERS,[100*matrices[(*PRIMARY,l)][:,1].mean() for l in LAYERS],
                 linestyle='--',color='black',label='single window')
    for ax,title in zip(axes,('Group and singleton gain','Excess over singleton sum')):
        ax.axhline(0,color='gray',linewidth=.6)
        ax.set(xlabel='Decoder boundary',ylabel='Weighted answer mass (pp)',title=title)
        ax.legend()
    fig.savefig(output/'size_depth.pdf')
    plt.close(fig)
    fig, ax=plt.subplots(figsize=(6,4),layout='constrained')
    for start,label in [(0,'Positive pair excess'),(n,'Positive singleton gain')]:
        section=slice(start,start+n)
        ax.plot(LAYERS,100*mean[section],marker='o',label=label)
        ax.fill_between(LAYERS,100*lo[section],100*hi[section],alpha=.15)
    ax.axhline(100*DELTA,color='black',linestyle=':',label='Practical margin')
    ax.set(xlabel='Decoder boundary',ylabel='Weighted answer mass (pp)',
           title='Uniform pairs · simultaneous 95% bands')
    ax.legend()
    fig.savefig(output/'primary_horizon.pdf')
    plt.close(fig)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('runs',nargs='+',type=Path,help='Successful main shard job directories')
    args=parser.parse_args()
    rows=[]
    seen=set()
    pilot_digest=None
    for path in args.runs:
        name=(path/'stage').read_text().strip()
        if name not in {f'main-{i:02}' for i in range(20)} or name in seen:
            raise ValueError(f'Unexpected or repeated shard: {name}')
        seen.add(name)
        report_file=path/'pilot-report.json'
        report=json.loads(report_file.read_text())
        assert report['resolution_passed'] and report['source_hashes']==json.loads((path/'source-hashes.json').read_text())
        if pilot_digest is None:
            pilot_digest=digest(report_file)
        assert digest(report_file)==pilot_digest, 'Mixed pilot baselines'
        m,units,cfg=load(path/'results',DESIGN/f'{name}.json','main')
        assert cfg['dtype']=='fp16' and cfg['backend']=='flash_attention_2'
        rows.extend(extract(m,units))
    assert len(seen)==20 and len({r['image'] for r in rows})==200
    args.output.mkdir(parents=True,exist_ok=False)
    write_csv(args.output/'group_effects.csv',rows)
    summarize(rows,args.output)


if __name__=='__main__':
    main()
