"""Select image-disjoint official VQAv2 validation pairs before reading predictions."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import io
import json
from pathlib import Path
import random
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from prepare import BASE, EvalAIAnswerProcessor, SOURCE_HASHES, fetch, sha
from metrics import score

SEED = 2026112701
SOURCES = dict(SOURCE_HASHES, **{"complementary-val.zip": "4788add4425f17d301fbdbeb42b9ad855122ffc420ad23b5184af21dc3d2e716"})


def annotations(wanted):
    decoder = json.JSONDecoder()
    result = {}
    with ZipFile(BASE / "sources/annotations.zip") as z, z.open(z.namelist()[0]) as raw:
        stream = io.TextIOWrapper(raw, encoding="utf8")
        chunk = stream.read(65536).split('"annotations": [', 1)[1]
        while len(result) < len(wanted):
            chunk = chunk.lstrip(" \t\r\n,")
            try:
                row, end = decoder.raw_decode(chunk)
            except json.JSONDecodeError:
                part = stream.read(65536)
                if not part:
                    raise
                chunk += part
                continue
            if row["question_id"] in wanted:
                result[row["question_id"]] = row
            chunk = chunk[end:]
    return result


def select(count=80, seed=SEED, limit=1000, extra_images=()):
    for name, digest in SOURCES.items():
        assert sha(BASE / "sources" / name) == digest
    prior_path = HERE.parent / "input.json"
    prior = json.loads(prior_path.read_text())
    reserved = {e["coco_id"] for e in prior["pilot"] + prior["main_pool"]}
    assert len(reserved) == 650
    reserved.update(extra_images)
    with ZipFile(BASE / "sources/complementary-val.zip") as z:
        pairs = json.loads(z.read(z.namelist()[0]))
    random.Random(seed).shuffle(pairs)
    candidates = pairs[:limit]
    wanted = {q for pair in candidates for q in pair}
    with ZipFile(BASE / "sources/questions.zip") as z:
        questions = {q["question_id"]: q for q in json.loads(z.read(z.namelist()[0]))["questions"]
                     if q["question_id"] in wanted}
    labels = annotations(wanted)
    normalize = EvalAIAnswerProcessor()
    counts_by_id = {q: Counter(normalize(a["answer"]) for a in label["answers"]) for q, label in labels.items()}
    modes = {q: min(counts, key=lambda a: (-counts[a], a)) for q, counts in counts_by_id.items()}
    mode_score = score([dict(question_id=q, annotation=v) for q, v in labels.items()], modes)
    used = set()
    exclusions = Counter()
    accepted = []
    for ids in candidates:
        left, right = [questions[q] for q in ids]
        images = {left["image_id"], right["image_id"]}
        if len(images) != 2 or images & (reserved | used):
            exclusions["image_overlap"] += 1
            continue
        if left["question"] != right["question"]:
            exclusions["different_prompt"] += 1
            continue
        sides, counts = [], []
        for q in (left, right):
            label = labels[q["question_id"]]
            assert q["image_id"] == label["image_id"]
            assert len(label["answers"]) == len({a["answer_id"] for a in label["answers"]}) == 10
            counts.append(counts_by_id[q["question_id"]])
            sides.append(dict(question_id=q["question_id"], image_id=f"COCO_val2014_{q['image_id']:012d}",
                              prompt=q["question"] + "\nAnswer the question using a single word or phrase.",
                              annotation=label))
        if set(counts[0]) & set(counts[1]) or any("" in c for c in counts) or any(mode_score[q] < 1 for q in ids):
            exclusions["ambiguous_answers"] += 1
            continue
        accepted.append(sides)
        used.update(images)
        if len(accepted) == count:
            break
    assert len(accepted) == count and len(used) == 2*count
    return dict(seed=seed, sources=SOURCES, prior_sha256=sha(prior_path), exclusions=dict(exclusions), pairs=accepted)


if __name__ == "__main__":
    manifest = select()
    entries = [e for pair in manifest["pairs"] for e in pair]
    with ThreadPoolExecutor(max_workers=8) as pool:
        verified = list(pool.map(fetch, entries))
    manifest["pairs"] = [verified[i:i+2] for i in range(0, len(verified), 2)]
    dest = HERE / "input.json"
    if dest.exists():
        assert json.loads(dest.read_text()) == manifest
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n")
    tmp.replace(dest)
    print("80 pairs verified", sha(dest))
