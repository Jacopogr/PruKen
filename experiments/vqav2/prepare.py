"""Freeze a random validation sample and fetch only its official COCO JPEGs."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import random
import sys
import time
from urllib.request import urlopen
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "artifacts/vqav2"
SEED = 2026112503
SOURCE_HASHES = {
    "questions.zip": "e71f6c5c3e97a51d050f28243e262b28cd0c48d11a6b4632d769d30d3f93222a",
    "annotations.zip": "0caae7c8d1dafd852727f5ac046bc1efca9b72026bd6ffa34fc489f3a7b3291e",
    "vqaEval.py": "f08edfcad5be0112500993e245c706b6cb928eadebe203f89f838e5e0d04bec8",
}
sys.path.insert(0, str(ROOT / "third_party/information-horizon/llava/eval"))
from m4c_evaluator import EvalAIAnswerProcessor


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_sample():
    for name, digest in SOURCE_HASHES.items():
        assert sha(BASE / "sources" / name) == digest
    with ZipFile(BASE / "sources/questions.zip") as z:
        data = json.loads(z.read("v2_OpenEnded_mscoco_val2014_questions.json"))
    assert data["data_subtype"] == "val2014" and len(data["questions"]) == 214354
    by_image = {}
    for q in data["questions"]:
        im = q["image_id"]
        if im not in by_image or q["question_id"] < by_image[im]["question_id"]:
            by_image[im] = q
    order = random.Random(SEED).sample(sorted(by_image), len(by_image))
    # Keep a reserve for empty canonical answers before locking the first 650.
    candidates = {by_image[i]["question_id"] for i in order[:750]}
    decoder = json.JSONDecoder()
    labels = {}
    with ZipFile(BASE / "sources/annotations.zip") as z, z.open("v2_mscoco_val2014_annotations.json") as f:
        stream = io.TextIOWrapper(f, encoding="utf8")
        chunk = stream.read(65536).split('"annotations": [', 1)[1]
        while len(labels) < len(candidates):
            chunk = chunk.lstrip(" \r\n\t,")
            try:
                label, end = decoder.raw_decode(chunk)
            except json.JSONDecodeError:
                block = stream.read(65536)
                if not block:
                    raise
                chunk += block
                continue
            if label["question_id"] in candidates:
                labels[label["question_id"]] = label
            chunk = chunk[end:]
    normalize = EvalAIAnswerProcessor()
    import sentencepiece as spm
    models = json.loads((ROOT / "artifacts/models.json").read_text())
    sp = spm.SentencePieceProcessor(model_file=str(Path(models["liuhaotian/llava-v1.5-7b"]["path"]) / "tokenizer.model"))
    examples = []
    for im in order[:750]:
        q = by_image[im]
        gt = labels[q["question_id"]]
        assert gt["image_id"] == im and len({v["answer_id"] for v in gt["answers"]}) == 10
        counts = Counter(normalize(v["answer"]) for v in gt["answers"])
        target = min(counts, key=lambda v: (-counts[v], v))
        if not target:
            continue
        forms = sorted({target, target[:1].upper() + target[1:]})
        paths = sorted({tuple(sp.encode(s) + [sp.eos_id()]) for s in forms})
        assert all(len(p) >= 2 for p in paths)
        name = f"COCO_val2014_{im:012d}"
        examples.append(dict(question_id=q["question_id"], image_id=name, coco_id=im,
                             prompt=q["question"] + "\nAnswer the question using a single word or phrase.",
                             annotation=gt, target_answer=target, reference_ids=sp.encode(target), paths=paths))
        if len(examples) == 650:
            break
    assert len(examples) == 650
    return examples


def fetch(e):
    from PIL import Image
    name = e["image_id"] + ".jpg"
    path = BASE / "images" / name
    if not path.exists():
        url = "https://s3.amazonaws.com/images.cocodataset.org/val2014/" + name
        for attempt in range(4):
            try:
                with urlopen(url, timeout=45) as response:
                    pixels = response.read()
                with Image.open(io.BytesIO(pixels)) as img:
                    assert img.format == "JPEG"
                    img.verify()
                temp = path.with_suffix(".tmp")
                temp.write_bytes(pixels)
                temp.replace(path)
                break
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(2 ** attempt)
    return dict(e, image_sha256=sha(path))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=["select", "images"])
    stage = cli.parse_args().stage
    plan = BASE / "selection.json"
    if stage == "select":
        plan.write_text(json.dumps(read_sample()) + "\n")
    else:
        examples = json.loads(plan.read_text())
        (BASE / "images").mkdir(exist_ok=True)
        with ThreadPoolExecutor(max_workers=8) as pool:
            records = list(pool.map(fetch, examples))
        manifest = dict(seed=SEED, sources=SOURCE_HASHES, pilot=records[:50], main_pool=records[50:])
        dest = HERE / "input.json"
        if dest.exists():
            assert json.loads(dest.read_text()) == manifest
        dest.write_text(json.dumps(manifest, indent=2) + "\n")
        print("50 pilot and 600 reserved confirmation images verified", flush=True)
