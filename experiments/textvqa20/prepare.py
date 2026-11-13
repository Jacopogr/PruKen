"""Select first 20 records in the official JSONL; preserve OCR prompts verbatim."""
import hashlib
import json
from pathlib import Path
import zipfile

root = Path(__file__).resolve().parents[2]
a = root / 'artifacts'
source = a / 'questions.jsonl'
rows = [json.loads(x) for x in source.read_text().splitlines()][:20]
assert len(rows) == 20
annotations = json.loads((a / 'TextVQA_0.5.1_val.json').read_text())['data']
lookup = {(x['image_id'], x['question'].lower()): x for x in annotations}
manifest = []
(a / 'images').mkdir(exist_ok=True)
with zipfile.ZipFile(a / 'train_val_images.zip') as z:
    names = {Path(n).name: n for n in z.namelist() if n.endswith('.jpg')}
    for i, row in enumerate(rows):
        gt = lookup[(row['question_id'], row['text'].split('\n')[0].lower())]
        data = z.read(names[row['image']])
        (a / 'images' / row['image']).write_bytes(data)
        manifest.append(dict(index=i, image_id=row['question_id'], question_id=gt['question_id'],
                             image_sha256=hashlib.sha256(data).hexdigest(), prompt=row['text']))
(a / 'subset.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows))
(root / 'experiments/textvqa20/subset.json').write_text(json.dumps(dict(
    criterion='First 20 records in official llava_textvqa_val_v051_ocr.jsonl file order',
    source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(), examples=manifest), indent=2)+'\n')
