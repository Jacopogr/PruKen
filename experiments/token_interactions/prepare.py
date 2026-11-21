"""Freeze candidate pairs independently of interaction measurements."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from protocol import LAYERS, SEED, pairs_for

root=Path(__file__).resolve().parents[2]
source=root/'experiments/textvqa200/subset.json'
manifest=json.loads(source.read_text())
annotations=json.loads((root/'artifacts/TextVQA_0.5.1_val.json').read_text())['data']
lookup={x['question_id']:x for x in annotations}
# Normalization is the repository's official answer processor, imported without model dependencies.
import importlib.util
spec=importlib.util.spec_from_file_location('official',root/'third_party/information-horizon/llava/eval/m4c_evaluator.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
normalize=mod.EvalAIAnswerProcessor()
examples=[]
for item in manifest['examples']:
    counts=Counter(normalize(x) for x in lookup[item['question_id']]['answers'])
    target=sorted(counts,key=lambda x:(-counts[x],x))[0]
    assert target, 'Empty reference answer'
    examples.append(dict(**item,target_answer=target,pairs=pairs_for(item['question_id'])))
protocol=dict(seed=SEED,layers=LAYERS,population=200,examples=examples,
    target_rule='Most frequent official-normalized annotation answer; lexical tie-break',
    position_policy='Preserve original RoPE positions; delete visual rows at boundary k before layer k',
    metric='First reference answer token probability; FP32 softmax over FP16 logits',
    source_manifest_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
    annotation_sha256=manifest['annotation_sha256'],
    probe=dict(indices=list(range(5)),layers=[0,24],pairs_per_kind=2),
    thresholds=dict(singleton_abs=0.01,joint_gain=0.05,interaction=0.02),
    threshold_note='Descriptive fixed probability-point thresholds; not tuned on interaction outcomes; export continuous values')
p=root/'experiments/token_interactions/manifest.json'
if p.exists(): assert json.loads(p.read_text())==protocol,'Different frozen protocol'
p.write_text(json.dumps(protocol,indent=2)+'\n')
print('Frozen 200 questions; 16 nonoverlapping pairs each; 5 depths; 50000 configurations maximum')
