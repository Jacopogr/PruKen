"""Outcome-blind stratified calibration sample, with the known case kept separate."""
import copy
import hashlib
import json
from pathlib import Path
import random
import sentencepiece as spm
from protocol import SEED,KINDS,coalitions

ROOT=Path(__file__).resolve().parents[2]


def main():
    source=ROOT/'artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it/manifest.json'
    original=json.loads(source.read_text());byid={e['question_id']:e for e in original['examples']}
    models=json.loads((ROOT/'artifacts/models.json').read_text())
    sp=spm.SentencePieceProcessor(model_file=str(Path(models['liuhaotian/llava-v1.5-7b']['path'])/'tokenizer.model'))
    ann_path=ROOT/'artifacts/TextVQA_0.5.1_val.json'
    ann={e['question_id']:e for e in json.loads(ann_path.read_text())['data']}
    eligible=[];seen=set()
    for e in sorted(original['examples'],key=lambda e:e['question_id']):
        if e['image_id'] in seen:continue
        seen.add(e['image_id'])
        if e['question_id']!=38048:eligible.append(e)
    strata=[[e for e in eligible if (sp.encode(e['target_answer'])[0]==29871)==flag] for flag in [True,False]]
    rng=random.Random(SEED)
    selected=[sorted(rng.sample(s,20),key=lambda e:e['question_id']) for s in strata]
    ordered=[e for pair in zip(*selected) for e in pair]
    def freeze(e,diagnostic=False):
        e=copy.deepcopy(e)
        e['groups']=[g for g in e['groups'] if g['kind'] in (['question_top'] if diagnostic else KINDS)]
        e.pop('question_selection',None)
        e['reference_token_ids']=sp.encode(e['target_answer'])
        e['initial_boundary']=e['reference_token_ids'][0]==29871
        e['reference_answers']=ann[e['question_id']]['answers']
        e['diagnostic_only']=diagnostic
        return e
    examples=[freeze(e) for e in ordered]
    assert len({e['image_id'] for e in examples})==40
    manifest=dict(seed=SEED,layers=[0,8,16,24,28],ocr=True,kinds=KINDS,examples=examples,
        diagnostic_examples=[freeze(byid[38048],True)],
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        annotation_sha256=hashlib.sha256(ann_path.read_bytes()).hexdigest(),
        original_stratum_sizes=[len(s) for s in strata],
        sampling='Keep lowest qid per image, exclude known case 38048, sample 20 initial-boundary and 20 other references with fixed RNG; interleave strata. Calibration, not held-out or population representative.',
        max_new_tokens=128,appendix12_replication=False,
        sequence_policy='Teacher-force reference tokens with intervention active; EOS excluded from reference likelihood, generation stops at EOS or 128 tokens. Preserve original visual/text position IDs.')
    target=Path(__file__).with_name('manifest.json')
    if target.exists():assert json.loads(target.read_text())==manifest
    target.write_text(json.dumps(manifest,indent=2)+'\n')
    total=sum(len(coalitions(e['groups'])) for e in examples+manifest['diagnostic_examples'])*5
    print(f'Frozen 40 calibration images + 1 separate diagnostic; main conditions {total}')


if __name__=='__main__':main()
