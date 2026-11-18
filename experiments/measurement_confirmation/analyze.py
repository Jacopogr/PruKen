"""The single preregistered paired diagnostic-oracle contrast on fresh images."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

ORDER={'uniform':0,'diverse':1,'question_top':2}
METRICS=['first_probability','variant_log_weighted_mass','mean_reference_log_probability','variant_log_mass']


def main():
    p=argparse.ArgumentParser();p.add_argument('run',type=Path);a=p.parse_args()
    manifest=json.loads((a.run/'manifest.json').read_text())
    audit=json.loads((a.run/'results/audit.json').read_text());assert audit['status']=='passed'
    cfg=json.loads((a.run/'results/config.json').read_text())
    assert cfg['manifest_sha256']==hashlib.sha256((a.run/'manifest.json').read_bytes()).hexdigest()
    assert len(manifest['examples']) in [200,500]
    rows={}
    timing=dict(teacher_seconds=0.,generation_seconds=0.,variant_seconds=0.)
    peak=0;caps=0;conditions=0
    for line in (a.run/'results/conditions.jsonl').open():
        r=json.loads(line);conditions+=1
        for k in timing:timing[k]+=r[k]
        peak=max(peak,r['peak_allocated_bytes']);caps+=r['generation_truncated']
        if len(r['kept_visual_tokens']) in [0,4,576]:rows[r['question_id'],r['layer'],tuple(r['kept_visual_tokens'])]=r
    assert conditions==audit['conditions']
    selections=[];comparisons=[]
    ids=[e['question_id'] for e in manifest['examples']]
    assert len(ids)==len(set(ids))==len({e['image_id'] for e in manifest['examples']})
    assert not set(manifest['excluded_images']) & {e['image_id'] for e in manifest['examples']}
    weights=np.random.default_rng(2026111703).multinomial(len(ids),np.full(len(ids),1/len(ids)),size=10000)/len(ids)
    for layer in cfg['layers']:
        chosen={m:[] for m in METRICS}
        for e in manifest['examples']:
            gs=sorted(e['groups'],key=lambda g:(ORDER[g['kind']],g['repeat']))
            candidates=[rows[e['question_id'],layer,tuple(sorted(g['tokens']))] for g in gs]
            for m in METRICS:
                index=max(range(6),key=lambda i:candidates[i][m])
                r=candidates[index];chosen[m].append(r['textvqa_score'])
                selections.append(dict(question_id=e['question_id'],image_id=e['image_id'],initial_boundary=e['initial_boundary'],
                    layer=layer,metric=m,kind=gs[index]['kind'],repeat=gs[index]['repeat'],tokens=gs[index]['tokens'],
                    generated_text=r['generated_text'],textvqa_score=r['textvqa_score'],metric_value=r[m]))
        for m in METRICS[1:]:
            delta=np.array(chosen[m])-np.array(chosen['first_probability'])
            lo,hi=np.quantile(weights@delta,[.025,.975])
            comparisons.append(dict(primary=layer==0 and m=='variant_log_weighted_mass',layer=layer,metric=m,
                baseline='first_probability',images=len(ids),mean_score_difference=float(delta.mean()),
                ci95=[float(lo),float(hi)],improved=int((delta>0).sum()),same=int((delta==0).sum()),worse=int((delta<0).sum())))
    report=dict(status='passed',primary=next(r for r in comparisons if r['primary']),comparisons=comparisons,
        initial_boundary_images=sum(e['initial_boundary'] for e in manifest['examples']),conditions=conditions,
        timing=timing,load_seconds=cfg['load_seconds'],peak_allocated_gib=peak/2**30,generation_truncated=caps,
        conditions_sha256=hashlib.sha256((a.run/'results/conditions.jsonl').read_bytes()).hexdigest(),
        note='Single primary paired oracle-utility contrast; other comparisons exploratory. Ground-truth-dependent metrics are not deployable selectors.')
    (a.run/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
    (a.run/'oracle_selections.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in selections))
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
