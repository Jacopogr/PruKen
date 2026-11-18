"""Freeze numerical-check cohort before any new precision outcomes."""
import copy
import hashlib
import json
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
RUN=ROOT/'artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it'


def main():
    source=RUN/'manifest.json';m=json.loads(source.read_text())
    # Outcome-blind with respect to precision and to the existing performance:
    # draw using IDs alone, without conditioning on errors, ranks or gains.
    ids=sorted(e['question_id'] for e in m['examples'])
    random_ids=random.Random(2026111705).sample(ids,20)
    chosen=[json.loads(s) for s in (RUN/'oracle_selections.jsonl').read_text().splitlines()]
    index={(r['question_id'],r['layer'],r['metric']):r for r in chosen}
    diagnostic=[q for q in ids if index[q,0,'first_probability']['textvqa_score']!=index[q,0,'variant_log_weighted_mass']['textvqa_score']]
    assert len(diagnostic)==13
    m=copy.deepcopy(m);m['examples']=[e for e in m['examples'] if e['question_id'] in set(random_ids+diagnostic)]
    for e in m['examples']:
        e['robustness_random20']=e['question_id'] in random_ids
        e['robustness_diagnostic13']=e['question_id'] in diagnostic
    m.update(layers=[0,24],complete_candidates_only=True,
        variant_scope='Empty, full and six complete quartets; numerical check only',
        robustness=dict(seed=2026111705,random20=random_ids,diagnostic13=diagnostic,
            source_manifest_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            purpose='Random20 is the primary numerical stability subset; diagnostic13 selected by known score change is separately reported. No pooled population estimate. Fixed candidates and original annotations. Three profiles: FP16 FlashAttention, FP16 eager, FP32 eager, including greedy generation.'))
    path=HERE/'robustness_manifest.json'
    if path.exists():assert json.loads(path.read_text())==m
    path.write_text(json.dumps(m,indent=2)+'\n')
    print(json.dumps(dict(images=len(m['examples']),random_images=20,diagnostic_images=13,
        overlap=len(set(random_ids)&set(diagnostic)),conditions_per_profile=len(m['examples'])*2*8),indent=2))


if __name__=='__main__':main()
