"""Freeze all observed cases and full candidate controls before precision rerun."""
import copy
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'experiments/measurement_validity'))
from protocol import coalitions


def main():
    source=ROOT/'artifacts/joint-coding-main-541535.hpc3-head1.unitn.it'
    events=json.loads((source/'analysis-main/events.json').read_text())
    flagged=[e for e in events if e['decoded_complementarity']]
    ids=sorted({e['question_id'] for e in flagged});assert ids==[35890,36413,37906,37951] and len(flagged)==8
    m=copy.deepcopy(json.loads((source/'manifest.json').read_text()))
    m['examples']=[e for e in m['examples'] if e['question_id'] in ids];m['layers']=[0]
    selection=dict(images=ids,original_flags=[{k:e[k] for k in ['question_id','kind','repeat','tokens']} for e in flagged],
        source_manifest_sha256=hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest(),
        source_events_sha256=hashlib.sha256((source/'analysis-main/events.json').read_bytes()).hexdigest(),
        outcome_selected=True,selection='All original decoded-complementarity images; all six quartet controls and coalitions retained; no exclusion by new precision outcomes')
    m['case_followup']=selection
    m['joint_pilot']['numerical_ids']=ids;m['joint_pilot']['scope']='Outcome-selected case diagnostic, not a random numerical subset'
    count=sum(len(coalitions(e['groups'])) for e in m['examples']);vc=sum(len(coalitions(e['groups']))*len(e['answer_variants']) for e in m['examples'])
    selection.update(conditions_per_profile=count,variant_passes_per_profile=vc)
    for path,data in [(HERE/'manifest.json',m),(HERE/'selection.json',selection)]:
        if path.exists():assert json.loads(path.read_text())==data
        path.write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(selection,indent=2))


if __name__=='__main__':main()
