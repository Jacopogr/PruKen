"""Freeze new image-disjoint samples and answer variants without model outputs."""
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import zipfile
import sentencepiece as spm

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
SEED=2026111702


def save(path,value):
    if path.exists(): assert json.loads(path.read_text())==value,'Refuse to replace frozen input'
    path.write_text(json.dumps(value,indent=2)+'\n')


def main():
    spec=importlib.util.spec_from_file_location('official',ROOT/'third_party/information-horizon/llava/eval/m4c_evaluator.py')
    official=importlib.util.module_from_spec(spec);spec.loader.exec_module(official)
    normalize=official.EvalAIAnswerProcessor();evaluator=official.TextVQAAccuracyEvaluator()
    models=json.loads((ROOT/'artifacts/models.json').read_text())
    sp=spm.SentencePieceProcessor(model_file=str(Path(models['liuhaotian/llava-v1.5-7b']['path'])/'tokenizer.model'))
    annpath=ROOT/'artifacts/TextVQA_0.5.1_val.json'
    anns=json.loads(annpath.read_text())['data'];lookup={(e['image_id'],e['question'].lower()):e for e in anns}
    annid={e['question_id']:e for e in anns}
    source=ROOT/'artifacts/questions.jsonl';rows=[json.loads(s) for s in source.read_text().splitlines()]
    old=[ROOT/'experiments/textvqa20/subset.json',ROOT/'experiments/textvqa200/subset.json']
    excluded={e['image_id'] for path in old for e in json.loads(path.read_text())['examples']}
    byimage={}
    for index,row in enumerate(rows):
        gt=lookup[row['question_id'],row['text'].split('\n')[0].lower()]
        if gt['image_id'] in excluded:continue
        if gt['image_id'] not in byimage or gt['question_id']<byimage[gt['image_id']][2]['question_id']:
            byimage[gt['image_id']]=(index,row,gt)
    empty_targets=[]
    for imageid,(_,_,gt) in list(byimage.items()):
        counts=Counter(normalize(x) for x in gt['answers'])
        if not sorted(counts,key=lambda x:(-counts[x],x))[0]:
            empty_targets.append(dict(image_id=imageid,question_id=gt['question_id']))
            del byimage[imageid]
    picked=random.Random(SEED).sample(sorted(byimage),500)
    def targets(e,gt):
        counts=Counter(normalize(x) for x in gt['answers'])
        target=sorted(counts,key=lambda x:(-counts[x],x))[0];assert target
        variants=set()
        for answer in gt['answers']:
            normalized=normalize(answer)
            variants.update([answer.strip(),normalized,normalized[:1].upper()+normalized[1:]])
        bytokens={}
        for text in sorted(variants):
            if not text:continue
            ids=sp.encode(text);assert ids and sp.eos_id() not in ids
            score=evaluator.eval_pred_list([dict(pred_answer=text,gt_answers=gt['answers'])])
            assert score>0
            key=tuple(ids+[sp.eos_id()])
            if key in bytokens:
                assert bytokens[key]['textvqa_weight']==score
                bytokens[key]['aliases'].append(text)
            else:bytokens[key]=dict(text=text,aliases=[text],token_ids=list(key),textvqa_weight=score)
        e.update(target_answer=target,reference_token_ids=sp.encode(target),
                 initial_boundary=sp.encode(target)[0]==29871,reference_answers=gt['answers'],
                 diagnostic_only=False,answer_variants=list(bytokens.values()))
        assert tuple(e['reference_token_ids']+[sp.eos_id()]) in bytokens
        return e
    image_dir=ROOT/'artifacts/measurement-confirmation/images';image_dir.mkdir(parents=True,exist_ok=True)
    examples=[]
    with zipfile.ZipFile(ROOT/'artifacts/train_val_images.zip') as archive:
        names={Path(n).name:n for n in archive.namelist() if n.endswith('.jpg')}
        for imageid in picked:
            index,row,gt=byimage[imageid];data=archive.read(names[row['image']])
            path=image_dir/row['image']
            if path.exists():assert path.read_bytes()==data
            else:path.write_bytes(data)
            e=dict(source_index=index,question_id=gt['question_id'],image_id=imageid,
                image_path=str(path.relative_to(ROOT)),image_sha256=hashlib.sha256(data).hexdigest(),prompt=row['text'],groups=[])
            examples.append(targets(e,gt))
    metadata=dict(seed=SEED,layers=[0,8,16,24,28],ocr=True,kinds=['uniform','diverse','question_top'],
        diagnostic_examples=[],max_new_tokens=128,variants=True,
        variant_scope='Empty, full and six complete quartets; original metrics/generation on every subset',
        sampling='Uniform without replacement over remaining images, lowest question ID per image; unsorted RNG order; first 200 of 500 is a nested uniform sample.',
        excluded_images=sorted(excluded),empty_canonical_reference_exclusions=empty_targets,eligible_images=len(byimage),
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),annotation_sha256=hashlib.sha256(annpath.read_bytes()).hexdigest(),
        variant_rule='All original stripped annotation strings + official-normalized forms + normalized forms with first character uppercase; unique token sequences, append EOS; retain official positive soft-score weights. No model-output-derived variants.')
    for count in [200,500]:save(HERE/f'input{count}.json',dict(metadata,examples=examples[:count]))
    oldprobe=json.loads((ROOT/'experiments/measurement_validity/manifest.json').read_text())['examples'][:5]
    probe=[]
    for original in oldprobe:
        e=dict(original);e['image_path']='artifacts/textvqa200/images/'+e['image_id']+'.jpg'
        probe.append(targets(e,annid[e['question_id']]))
    save(HERE/'probe_manifest.json',dict(metadata,examples=probe,sampling='Five previously explored calibration images, excluded from new confirmation'))
    summary=dict(seed=SEED,eligible_images=len(byimage),excluded_images=len(excluded),empty_reference_exclusions=len(empty_targets),
        sample500=len(examples),sample200=200,
        initial_boundary500=sum(e['initial_boundary'] for e in examples),
        initial_boundary200=sum(e['initial_boundary'] for e in examples[:200]),
        variants500=dict(mean=sum(len(e['answer_variants']) for e in examples)/500,max=max(len(e['answer_variants']) for e in examples)),
        variants_probe=[len(e['answer_variants']) for e in probe])
    save(HERE/'preparation.json',summary);print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
