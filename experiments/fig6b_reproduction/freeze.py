"""Freeze a uniform sample of 1000 official TextVQA val questions (OCR prompts) before any inference."""
import hashlib
import json
import random
import sys
import zipfile
from pathlib import Path

import sentencepiece as spm

from rules import COUNT, HERE, ROOT, SAMPLE_SEED, best_answer, criterion_paths, read
sys.path.insert(0, str(ROOT / 'third_party/information-horizon/llava/eval'))
from m4c_evaluator import EvalAIAnswerProcessor  # noqa: E402


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    output = HERE / 'input.json'
    source = ROOT / 'artifacts/questions.jsonl'
    annotations = ROOT / 'artifacts/TextVQA_0.5.1_val.json'
    reference = read(HERE.parent / 'window_interactions/restoration_replica/cohort.json')
    assert sha(source) == reference['source_sha256'] and sha(annotations) == reference['annotation_sha256']
    lookup = {(e['image_id'], e['question'].lower()): e for e in read(annotations)['data']}
    rows = [json.loads(line) for line in source.read_text().splitlines()]
    assert len(rows) == len(lookup) == 5000
    models = read(ROOT / 'artifacts/models.json')
    sp = spm.SentencePieceProcessor(model_file=str(Path(models['liuhaotian/llava-v1.5-7b']['path']) / 'tokenizer.model'))
    assert sp.eos_id() == 2
    normalize = EvalAIAnswerProcessor()
    dest = ROOT / 'artifacts/fig6b-reproduction/images'
    dest.mkdir(parents=True, exist_ok=True)
    examples = []
    with zipfile.ZipFile(ROOT / 'artifacts/train_val_images.zip') as archive:
        names = {Path(n).name: n for n in archive.namelist() if n.endswith('.jpg')}
        for index in sorted(random.Random(SAMPLE_SEED).sample(range(len(rows)), COUNT)):
            row = rows[index]
            gt = lookup[row['question_id'], row['text'].split('\n')[0].lower()]
            assert 'Reference OCR token:' in row['text'] and len(gt['answers']) == 10
            answer, fallback = best_answer(gt['answers'], normalize)
            ids = sp.encode(answer)
            assert answer and ids and sp.eos_id() not in ids, (index, answer)
            pixels = archive.read(names[row['image']])
            path = dest / row['image']
            if path.exists():
                assert path.read_bytes() == pixels
            else:
                path.write_bytes(pixels)
            examples.append(dict(source_index=index, question_id=gt['question_id'], image_id=row['question_id'],
                                 prompt=row['text'], image_path=str(path.relative_to(ROOT)),
                                 image_sha256=hashlib.sha256(pixels).hexdigest(), target_answer=answer,
                                 target_fallback=fallback, reference_token_ids=ids,
                                 criterion_paths=criterion_paths(answer, sp.encode),
                                 reference_answers=gt['answers']))
    value = dict(seed=SAMPLE_SEED, count=COUNT, source_sha256=sha(source), annotation_sha256=sha(annotations),
                 target_rule='upstream textvqa_best_answer, lexicographic tie-break, raw-majority fallback',
                 examples=examples)
    if output.exists():
        assert read(output) == value, 'Refuse to replace frozen input'
    else:
        output.write_text(json.dumps(value, indent=1) + '\n')
    images = len({e['image_id'] for e in examples})
    print(f'{len(examples)} questions on {images} images; {sum(e["target_fallback"] for e in examples)} fallbacks')


if __name__ == '__main__':
    main()
