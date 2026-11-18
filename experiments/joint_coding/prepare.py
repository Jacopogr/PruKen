"""Freeze an ID-only pilot sample and numerical subset, reusing existing groups."""
import copy
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'experiments/measurement_validity'))
from protocol import coalitions


def freeze(path,m):
    if path.exists():assert json.loads(path.read_text())==m,'Refuse to replace frozen manifest'
    path.write_text(json.dumps(m,indent=2)+'\n')


def main():
    source=ROOT/'artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it/manifest.json'
    m=json.loads(source.read_text());ids=sorted(e['question_id'] for e in m['examples'])
    chosen=random.Random(2026111706).sample(ids,20)
    m=copy.deepcopy(m);byid={e['question_id']:e for e in m['examples']}
    m['examples']=[byid[q] for q in chosen]
    rng=random.Random(2026111707);numerical=[]
    for flag in [True,False]:
        pool=sorted(e['question_id'] for e in m['examples'] if e['initial_boundary']==flag)
        numerical+=rng.sample(pool,min(2,len(pool)))
    if len(numerical)<4:numerical+=rng.sample(sorted(set(chosen)-set(numerical)),4-len(numerical))
    m.update(layers=[0,8,16,24,28],variants=True,variant_all_coalitions=True,complete_candidates_only=False,
        variant_scope='All deduplicated coalitions including singleton/pair/triple',
        joint_pilot=dict(seed=2026111706,numerical_seed=2026111707,selected_ids=chosen,numerical_ids=numerical,
            source_manifest_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            scope='Explored-image calibration; selected by IDs, not outcomes; original fixed groups/variants.'))
    freeze(HERE/'manifest.json',m)
    n=copy.deepcopy(m);n['examples']=[e for e in m['examples'] if e['question_id'] in numerical];n['layers']=[0,24]
    freeze(HERE/'numerical_manifest.json',n)
    p=json.loads((ROOT/'experiments/measurement_confirmation/probe_manifest.json').read_text())
    p['examples']=p['examples'][:2];p.update(variant_all_coalitions=True,complete_candidates_only=False,
        layers=[0,24],variant_scope=m['variant_scope'],validate_variant_subsets=True)
    freeze(HERE/'probe_manifest.json',p)
    counts={}
    for name,data in [('main',m),('numerical',n),('probe',p)]:
        counts[name]=dict(images=len(data['examples']),groups=len(data['examples'])*6*len(data['layers']),
            conditions=sum(len(coalitions(e['groups'])) for e in data['examples'])*len(data['layers']),
            variant_passes=sum(len(coalitions(e['groups']))*len(e['answer_variants']) for e in data['examples'])*len(data['layers']))
    report=dict(counts=counts,main_ids=chosen,numerical_ids=numerical,
        initial_boundary_images=sum(e['initial_boundary'] for e in m['examples']),
        source_manifest_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
    freeze(HERE/'preparation.json',report);print(json.dumps(report,indent=2))


if __name__=='__main__':main()
