"""Audit new variant measurements and budget independent confirmation data."""
import argparse
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sources():
    paths=[HERE/'PROTOCOL.txt',HERE/'variants.py',HERE/'analyze.py',
           ROOT/'experiments/measurement_validity/run.py',ROOT/'experiments/measurement_validity/engine.py',
           ROOT/'experiments/measurement_validity/protocol.py',ROOT/'experiments/measurement_validity/verify.py',
           ROOT/'experiments/semantic_groups/build_manifest.py',ROOT/'experiments/semantic_groups/policies.py',
           ROOT/'experiments/representation_groups/selection.py']
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    # Keep the identifier used in frozen probe manifests. The protocol bytes are identical.
    hashes['experiments/measurement_confirmation/PROTOCOL.md'] = hashes.pop('experiments/measurement_confirmation/PROTOCOL.txt')
    return hashes


def main():
    p=argparse.ArgumentParser();p.add_argument('probe',type=Path);p.add_argument('--count',type=int,choices=[200,500],required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert json.loads((a.probe/'source-hashes.json').read_text())==sources(),'Source changed since validated probe'
    data=[]
    for name in ['results','precision-fp16','precision-fp32']:
        path=a.probe/name
        assert json.loads((path/'audit.json').read_text())['status']=='passed'
        assert json.loads((path/'complete.json').read_text())['status']=='passed'
        cfg=json.loads((path/'config.json').read_text());assert cfg['variants']
        assert cfg['manifest_sha256']==hashlib.sha256((HERE/'probe_manifest.json').read_bytes()).hexdigest()
        rows=[json.loads(x) for x in (path/'conditions.jsonl').read_text().splitlines()]
        data.append({(r['question_id'],r['layer'],tuple(r['kept_visual_tokens'])):r for r in rows})
    comparisons=[]
    for left,right,label in [(0,1,'FP16 eager minus FP16 FlashAttention'),(1,2,'FP32 eager minus FP16 eager')]:
        keys=data[1].keys();assert keys<=data[0].keys() and keys==data[2].keys()
        metrics={}
        for m in ['first_probability','mean_reference_log_probability','variant_log_mass','variant_log_weighted_mass']:
            diffs=[data[right][k][m]-data[left][k][m] for k in keys if m in data[left][k]]
            metrics[m]=dict(conditions=len(diffs),max_abs_difference=max(map(abs,diffs)),mean_difference=sum(diffs)/len(diffs))
        comparisons.append(dict(comparison=label,metrics=metrics))
    rows=list(data[0].values());base=sum(r['teacher_seconds']+r['generation_seconds'] for r in rows)/len(rows)
    variant=sum(r['variant_seconds'] for r in rows)/sum(len(r['answer_variants']) for r in rows)
    manifest=json.loads((HERE/f'input{a.count}.json').read_text())
    count=a.count*5*92 # Upper bound before candidate overlaps are known.
    variant_count=sum(len(e['answer_variants']) for e in manifest['examples'])*5*8
    seconds=count*base+variant_count*variant
    budget=28500 if a.count==200 else 72000
    assert 1.4*seconds+600<budget,'Runtime exceeds budget with 40% headroom; do not start a doomed run'
    report=dict(status='passed',count=a.count,probe=str(a.probe),input_sha256=hashlib.sha256((HERE/f'input{a.count}.json').read_bytes()).hexdigest(),
        max_conditions=count,variant_passes_upper_bound=variant_count,
        base_seconds_per_condition=base,seconds_per_variant_including_probe_checks=variant,
        projected_work_seconds=seconds,budget_with_headroom_seconds=1.4*seconds+600,requested_wall_seconds=budget,
        numerical_comparisons=comparisons,
        note='Two explored images for precision diagnostics, not a global error bound; no generation FP32 repeat. Probe variant times include extra validation passes.')
    a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
