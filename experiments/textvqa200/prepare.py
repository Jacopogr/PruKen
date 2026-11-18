"""Reproducible uniform sample of 200 TextVQA questions, independent of scores."""
import hashlib
import json
from pathlib import Path
import random
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261114
COUNT = 200

def main():
    source = ROOT/'artifacts/questions.jsonl'
    annotations = ROOT/'artifacts/TextVQA_0.5.1_val.json'
    rows = [json.loads(x) for x in source.read_text().splitlines()]
    reference = json.loads((ROOT/'experiments/textvqa20/subset.json').read_text())
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert digest == reference['source_sha256'], 'Unexpected source questions'
    lookup = {(x['image_id'], x['question'].lower()): x
              for x in json.loads(annotations.read_text())['data']}
    indices = sorted(random.Random(SEED).sample(range(len(rows)), COUNT))
    selected = [rows[i] for i in indices]
    target = ROOT/'artifacts/textvqa200'
    (target/'images').mkdir(parents=True, exist_ok=True)
    entries = []
    with zipfile.ZipFile(ROOT/'artifacts/train_val_images.zip') as archive:
        names = {Path(n).name: n for n in archive.namelist() if n.endswith('.jpg')}
        for index, row in zip(indices, selected):
            gt = lookup[(row['question_id'], row['text'].split('\n')[0].lower())]
            data = archive.read(names[row['image']])
            (target/'images'/row['image']).write_bytes(data)
            entries.append(dict(source_index=index, question_id=gt['question_id'],
                image_id=row['question_id'], image_sha256=hashlib.sha256(data).hexdigest(), prompt=row['text']))
    assert len({x['question_id'] for x in entries}) == COUNT
    content = ''.join(json.dumps(row)+'\n' for row in selected)
    manifest = dict(count=COUNT, seed=SEED, population=len(rows),
        criterion='random.Random(seed).sample(range(population), count), sorted source indices; no filtering by outcomes',
        source_sha256=digest, annotation_sha256=hashlib.sha256(annotations.read_bytes()).hexdigest(),
        subset_sha256=hashlib.sha256(content.encode()).hexdigest(),
        unique_images=len({x['image_id'] for x in entries}),
        overlap_textvqa20_question_ids=sorted({x['question_id'] for x in entries} & {x['question_id'] for x in reference['examples']}),
        examples=entries)
    manifest_path = ROOT/'experiments/textvqa200/subset.json'
    if manifest_path.exists():
        assert json.loads(manifest_path.read_text()) == manifest, 'Refusing to replace a different sample'
    (target/'subset.jsonl').write_text(content)
    manifest_path.write_text(json.dumps(manifest, indent=2)+'\n')
    print(f'Selected {COUNT}/{len(rows)} questions, {manifest["unique_images"]} images; seed {SEED}')

if __name__ == '__main__':
    main()
