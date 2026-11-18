"""Freeze no-OCR prompts and quartets using the previous questions/answer targets."""
import hashlib
import json
from pathlib import Path
from protocol import LAYERS,SEED,without_ocr,groups_for
root=Path(__file__).resolve().parents[2]
source=root/'experiments/token_interactions/manifest.json'
base=json.loads(source.read_text())
examples=[]
for e in base['examples']:
    examples.append(dict(question_id=e['question_id'],image_id=e['image_id'],image_sha256=e['image_sha256'],
        source_index=e['source_index'],source_prompt_with_ocr=e['prompt'],prompt=without_ocr(e['prompt']),
        target_answer=e['target_answer'],groups=groups_for(e['question_id'])))
manifest=dict(seed=SEED,layers=LAYERS,population=200,examples=examples,ocr=False,group_size=4,
    source_manifest_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
    target_rule=base['target_rule'],thresholds=base['thresholds'],annotation_sha256=base['annotation_sha256'],
    position_policy=base['position_policy'],
    probe=dict(indices=list(range(5)),layers=[0,24],groups_per_kind=1),
    note='All 16 subsets per quartet, four local 2x2 and four dispersed disjoint quartets; thresholds retained from earlier pair study; no outcome-based selection')
p=root/'experiments/group_interactions/manifest.json'
if p.exists(): assert json.loads(p.read_text())==manifest,'Frozen manifest differs'
p.write_text(json.dumps(manifest,indent=2)+'\n')
print('Frozen 200 no-OCR prompts, 8 quartets each; 122000 configurations and 8000 quartet/depth records')
