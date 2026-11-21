"""Freeze an image-disjoint TextVQA cohort before inference and enumerate the exact subset family."""
import hashlib
import json
import random
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'minimal_subsets'))
from prepare_cases import ROOT, digest, freeze, read, subsets
from design import candidates

BASE = ROOT / 'artifacts/window-restoration-replica'
COHORT = HERE / 'cohort.json'
SEED = 2026112103
COUNT = 100
PARTS = 8


def family(entry):
    return sorted({s for group in entry['groups'] for s in subsets(group)}, key=lambda s: (len(s), s))


def prepare():
    ex = ROOT / 'experiments'
    prior = ['textvqa20/subset.json', 'textvqa200/subset.json', 'textvqa400/subset.json',
             'token_interactions/manifest.json', 'group_interactions/manifest.json',
             'representation_groups/selected_manifest.json', 'representation_groups_ocr/manifest.json',
             'semantic_groups/input_manifest.json', 'measurement_validity/manifest.json',
             'joint_coding/manifest.json', 'measurement_confirmation/input500.json']
    excluded = set()
    for name in prior:
        m = read(ex / name)
        excluded.update(m.get('excluded_images', []))
        excluded.update(e['image_id'] for e in m['examples'] + m.get('diagnostic_examples', []))
    source = ROOT / 'artifacts/questions.jsonl'
    annotation = ROOT / 'artifacts/TextVQA_0.5.1_val.json'
    baseline = read(ex / 'textvqa400/subset.json')
    assert digest(source) == baseline['source_sha256'] and digest(annotation) == baseline['annotation_sha256']
    labels = {(e['image_id'], e['question'].lower()): e for e in read(annotation)['data']}
    by_image = {}
    for index, row in enumerate(map(json.loads, source.read_text().splitlines())):
        im = row['question_id']
        if im in excluded:
            continue
        gt = labels[im, row['text'].split('\n')[0].lower()]
        if im not in by_image or gt['question_id'] < by_image[im][2]['question_id']:
            by_image[im] = index, row, gt
    sample = random.Random(SEED).sample(sorted(by_image), COUNT)
    out = BASE / 'images'
    out.mkdir(parents=True, exist_ok=True)
    examples = []
    with zipfile.ZipFile(ROOT / 'artifacts/train_val_images.zip') as archive:
        names = {Path(n).name: n for n in archive.namelist() if n.endswith('.jpg')}
        for im in sample:
            idx, row, gt = by_image[im]
            data = archive.read(names[row['image']])
            path = out / row['image']
            if path.exists():
                assert path.read_bytes() == data
            else:
                path.write_bytes(data)
            q = gt['question_id']
            groups = candidates(q)['orders']
            assert len({tuple(sorted(g)) for g in groups}) == 2 and all(len(set(g)) == 8 for g in groups)
            assert len(gt['answers']) == 10 and 'Reference OCR token:' in row['text']
            examples.append(dict(question_id=q, image_id=im, source_index=idx, prompt=row['text'],
                                 reference_answers=gt['answers'], image_path=str(path.relative_to(ROOT)),
                                 image_sha256=hashlib.sha256(data).hexdigest(), groups=groups))
    freeze(COHORT, dict(seed=SEED, available=len(by_image), excluded=len(excluded), source_sha256=digest(source),
                        annotation_sha256=digest(annotation), prior_sha256={n:digest(ex/n) for n in prior},
                        examples=examples))
    print(f'{len(examples)} images, {len(excluded)} excluded, {len(by_image)} eligible; SHA256 {digest(COHORT)}')


if __name__ == '__main__':
    prepare()
