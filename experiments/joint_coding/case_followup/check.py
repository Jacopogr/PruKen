"""Validate fixed-case provenance and measured budget without GPU inference."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'experiments/joint_coding'))
from check_probe import costs
sys.path.insert(0,str(ROOT/'experiments/measurement_validity'))
from protocol import coalitions


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    source=ROOT/'artifacts/joint-coding-main-541535.hpc3-head1.unitn.it'
    m=json.loads((HERE/'manifest.json').read_text());s=json.loads((HERE/'selection.json').read_text())
    original=json.loads((source/'manifest.json').read_text())
    assert hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest()==s['source_manifest_sha256']
    assert hashlib.sha256((source/'analysis-main/events.json').read_bytes()).hexdigest()==s['source_events_sha256']
    assert hashlib.sha256((source/'results/conditions.jsonl').read_bytes()).hexdigest()==json.loads((source/'analysis-main/analysis.json').read_text())['conditions_sha256']
    lookup={e['question_id']:e for e in original['examples']}
    for e in m['examples']:assert e==lookup[e['question_id']]
    assert sorted(e['question_id'] for e in m['examples'])==s['images']
    assert m['layers']==[0] and m['variant_all_coalitions'] and not m['complete_candidates_only']
    count=sum(len(coalitions(e['groups'])) for e in m['examples']);vc=sum(len(coalitions(e['groups']))*len(e['answer_variants']) for e in m['examples'])
    assert count==s['conditions_per_profile'] and vc==s['variant_passes_per_profile']
    work={};rates={}
    for profile in ['fp16-eager','fp32-eager']:
        rates[profile]=costs(source/profile)
        work[profile]=count*rates[profile]['base_seconds_per_condition']+vc*rates[profile]['seconds_per_variant']
    budget=1.5*sum(work.values())+600
    assert budget<3600,('One-hour budget too small',budget)
    result=dict(status='passed',outcome_selected=True,images=4,groups=24,conditions_per_profile=count,
        variant_passes_per_profile=vc,work_seconds=work,total_work_seconds=sum(work.values()),
        with_headroom_seconds=budget,requested_wall_seconds=3600,measured_rates=rates,
        manifest_sha256=hashlib.sha256((HERE/'manifest.json').read_bytes()).hexdigest())
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
