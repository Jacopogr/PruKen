"""Exact pilot counts and conservative budget before launching the full pilot."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'experiments/measurement_validity'))
from protocol import coalitions


def hashes():
    paths=list(HERE.glob('*.py'))+[HERE/'PROTOCOL.md']+[ROOT/f'experiments/measurement_validity/{name}.py' for name in ['run','verify','engine','protocol']]+[ROOT/'experiments/measurement_confirmation/variants.py']
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}


def costs(path):
    cfg=json.loads((path/'config.json').read_text());assert json.loads((path/'audit.json').read_text())['status']=='passed'
    count=0;variants=0;base=0.;seconds=0.
    for line in (path/'conditions.jsonl').open():
        r=json.loads(line);count+=1;variants+=len(r['answer_variants'])
        base+=r['teacher_seconds']+r['generation_seconds'];seconds+=r['variant_seconds']
        assert r['answer_variants'] or not cfg.get('variant_all_coalitions',False)
    return dict(base_seconds_per_condition=base/count,seconds_per_variant=seconds/variants,conditions=count,variant_passes=variants)


def main():
    p=argparse.ArgumentParser();p.add_argument('probe',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert json.loads((a.probe/'source-hashes.json').read_text())==hashes(),'Source changed since probe'
    cfg=json.loads((a.probe/'results/config.json').read_text())
    assert cfg['manifest_sha256']==hashlib.sha256((HERE/'probe_manifest.json').read_bytes()).hexdigest()
    probe=costs(a.probe/'results');assert probe['conditions']==340 and probe['variant_passes']==512
    previous=ROOT/'artifacts/measurement-robustness-539989.hpc3-head1.unitn.it'
    numerical={p:costs(previous/p) for p in ['fp16-eager','fp32-eager']}
    counts={};work={}
    for name,filename,rate in [('main','manifest.json',probe),('fp16-eager','numerical_manifest.json',numerical['fp16-eager']),('fp32-eager','numerical_manifest.json',numerical['fp32-eager'])]:
        manifest=HERE/filename;m=json.loads(manifest.read_text())
        count=sum(len(coalitions(e['groups'])) for e in m['examples'])*len(m['layers'])
        vc=sum(len(coalitions(e['groups']))*len(e['answer_variants']) for e in m['examples'])*len(m['layers'])
        counts[name]=dict(conditions=count,variant_passes=vc,manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest())
        work[name]=count*rate['base_seconds_per_condition']+vc*rate['seconds_per_variant']
    budget=1.5*sum(work.values())+600
    assert budget<14400,('Projection with headroom exceeds four-hour request; split allocations',budget)
    report=dict(status='passed',probe=str(a.probe),counts=counts,profile_work_seconds=work,total_work_seconds=sum(work.values()),
        with_50pct_headroom_and_startup_seconds=budget,requested_wall_seconds=14400,probe_cost=probe,numerical_cost=numerical,
        note='Projection uses actual probe pass counts and previous matched-backend FP32 costs; not a guarantee for longer prompts/answers. Probe includes extra independent forwards for all coalition sizes.')
    a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
