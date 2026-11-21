"""Prepare a fixed, image-disjoint K0 cohort from official TextVQA validation."""
import hashlib
import json
import random
import sys
import zipfile
from collections import Counter
from pathlib import Path

import sentencepiece as spm

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / 'measurement_confirmation'))
from prepare import targets, save
sys.path.insert(0, str(ROOT / 'third_party/information-horizon/llava/eval'))
from m4c_evaluator import EvalAIAnswerProcessor, TextVQAAccuracyEvaluator

COUNT = 336
SEED = 2026112104


def main():
    last = HERE.parent / 'window_interactions/restoration_replica/cohort.json'
    replica = json.loads(last.read_text())
    excluded = {e['image_id'] for e in replica['examples']}
    for name, expected_hash in replica['prior_sha256'].items():
        path = HERE.parent / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected_hash
        data = json.loads(path.read_text())
        excluded.update(data.get('excluded_images', []))
        for e in data['examples'] + data.get('diagnostic_examples', []):
            excluded.add(e['image_id'])
    assert len(excluded) == 980
    source = ROOT / 'artifacts/questions.jsonl'
    annotation = ROOT / 'artifacts/TextVQA_0.5.1_val.json'
    assert hashlib.sha256(source.read_bytes()).hexdigest() == replica['source_sha256']
    assert hashlib.sha256(annotation.read_bytes()).hexdigest() == replica['annotation_sha256']
    labels = {(e['image_id'], e['question'].lower()): e for e in json.loads(annotation.read_text())['data']}
    options = {}
    for index, row in enumerate(map(json.loads, source.read_text().splitlines())):
        im = row['question_id']
        gt = labels[im, row['text'].split('\n')[0].lower()]
        if im not in excluded and (im not in options or gt['question_id'] < options[im][2]['question_id']):
            options[im] = index, row, gt
    normalize = EvalAIAnswerProcessor()
    eligible = []
    for im, (_, _, gt) in options.items():
        counts = Counter(map(normalize, gt['answers']))
        if min(counts, key=lambda s: (-counts[s], s)):
            eligible.append(im)
    models = json.loads((ROOT / 'artifacts/models.json').read_text())
    tokenizer = spm.SentencePieceProcessor(model_file=str(Path(models['liuhaotian/llava-v1.5-7b']['path']) / 'tokenizer.model'))
    evaluator = TextVQAAccuracyEvaluator()
    dest = ROOT / 'artifacts/simple-criterion/images'
    dest.mkdir(parents=True, exist_ok=True)
    examples = []
    with zipfile.ZipFile(ROOT / 'artifacts/train_val_images.zip') as archive:
        names = {Path(n).name: n for n in archive.namelist() if n.endswith('.jpg')}
        for im in random.Random(SEED).sample(sorted(eligible), COUNT):
            index, row, gt = options[im]
            pixels = archive.read(names[row['image']])
            path = dest / row['image']
            if path.exists():
                assert path.read_bytes() == pixels
            else:
                path.write_bytes(pixels)
            e = dict(source_index=index, question_id=gt['question_id'], image_id=im, prompt=row['text'],
                     image_path=str(path.relative_to(ROOT)), image_sha256=hashlib.sha256(pixels).hexdigest(), groups=[])
            assert 'Reference OCR token:' in e['prompt'] and len(gt['answers']) == 10
            examples.append(targets(e, gt, normalize, evaluator, tokenizer))
    save(HERE / 'input.json', dict(seed=SEED, layers=[0], ocr=True, kinds=['uniform','diverse','question_top'],
         diagnostic_examples=[], max_new_tokens=128, variants=True, complete_candidates_only=True,
         variant_scope='empty, full and six K0 quartets', prior_cohort_sha256=hashlib.sha256(last.read_bytes()).hexdigest(),
         excluded_images=sorted(excluded), eligible_images=len(eligible), examples=examples))
    print(f'{COUNT} unique images from {len(eligible)} eligible, excluded {len(excluded)} prior images')


if __name__ == '__main__':
    main()
