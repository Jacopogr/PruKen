"""Use only the completed pilot's variance to dimension a fresh cohort."""
import hashlib
import json
import math
import random
import sys
import zipfile
from collections import Counter
from pathlib import Path
import sentencepiece as spm

from design import HERE,ROOT,SEED,read
sys.path.insert(0,str(HERE.parent/'simple_criterion'))
from prepare_cohort import targets, save, EvalAIAnswerProcessor, TextVQAAccuracyEvaluator


def main():
    result=read(HERE/'pilot_results/summary.json')
    count=max(336,math.ceil((1.96*result['primary_sd']/.025)**2))
    assert result['images']==24 and count==result['planned_n']
    previous=read(HERE.parent/'simple_criterion/input.json')
    excluded=set(previous['excluded_images']) | {e['image_id'] for e in previous['examples']}
    assert len(excluded)==1316
    freeze_sample(count, excluded, SEED, ROOT/'artifacts/criterion-budget/images', HERE/'input.json',
                  dict(stage='main', layers=[0,3], pilot_sd=result['primary_sd']))


def freeze_sample(count, excluded, seed, dest, output, metadata):
    source=ROOT/'artifacts/questions.jsonl'
    annotations=ROOT/'artifacts/TextVQA_0.5.1_val.json'
    original=read(HERE.parent/'window_interactions/restoration_replica/cohort.json')
    for name,path in [('source_sha256',source),('annotation_sha256',annotations)]:
        assert hashlib.sha256(path.read_bytes()).hexdigest()==original[name]
    lookup={(e['image_id'],e['question'].lower()):e for e in read(annotations)['data']}
    options={}
    for i,row in enumerate(map(json.loads,source.read_text().splitlines())):
        im=row['question_id']
        gt=lookup[im,row['text'].split('\n')[0].lower()]
        if im not in excluded and (im not in options or gt['question_id']<options[im][2]['question_id']):
            options[im]=(i,row,gt)
    normalize=EvalAIAnswerProcessor()
    evaluator=TextVQAAccuracyEvaluator()
    eligible=[]
    for im,(_,_,gt) in options.items():
        counts=Counter(map(normalize,gt['answers']))
        if min(counts,key=lambda s:(-counts[s],s)):
            eligible.append(im)
    models=read(ROOT/'artifacts/models.json')
    tokenizer=spm.SentencePieceProcessor(model_file=str(Path(models['liuhaotian/llava-v1.5-7b']['path'])/'tokenizer.model'))
    dest.mkdir(exist_ok=True,parents=True)
    examples=[]
    with zipfile.ZipFile(ROOT/'artifacts/train_val_images.zip') as z:
        names={Path(n).name:n for n in z.namelist() if n.endswith('.jpg')}
        for im in random.Random(seed).sample(sorted(eligible),count):
            i,row,gt=options[im]
            pixels=z.read(names[row['image']])
            path=dest/row['image']
            if path.exists():assert path.read_bytes()==pixels
            else:path.write_bytes(pixels)
            assert 'Reference OCR token:' in row['text'] and len(gt['answers'])==10
            e=dict(source_index=i,image_id=im,question_id=gt['question_id'],prompt=row['text'],groups=[],
                   image_path=str(path.relative_to(ROOT)),image_sha256=hashlib.sha256(pixels).hexdigest())
            examples.append(targets(e,gt,normalize,evaluator,tokenizer))
    save(output,dict(**metadata,seed=seed,examples=examples,eligible=len(eligible),excluded=sorted(excluded)))
    print(f'{count} images sampled from {len(eligible)} eligible after excluding {len(excluded)}')


if __name__=='__main__':
    main()
