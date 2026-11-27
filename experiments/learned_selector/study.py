"""Source manifests, map ranks and image-level sampling rules."""
import hashlib
import json
from pathlib import Path
import random
import sys
import tarfile

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "criterion_budget"))
from design import FULL, WINDOWS, SEED, ranking

SEEDS = (41, 42, 43)
TEACHERS = ("B", "C")


def percentiles(values):
    values = np.asarray(values)
    assert values.shape == (144,) and np.isfinite(values).all()
    _, indices, counts = np.unique(values, return_inverse=True, return_counts=True)
    middle = counts.cumsum() - (counts + 1) / 2
    return (middle[indices] / 143).astype(np.float32)


def top(values):
    return sorted(ranking(values)[:72])


def random_mask(question, seed):
    order = random.Random(f"{SEED}:{question}:{seed}").sample(range(144), 144)
    return sorted(t for w in order[:18] for t in WINDOWS[w])


def cohorts():
    training = []
    for source, count in [("first_token_case",384), ("criterion_depth",400)]:
        folder = HERE.parent / source
        path = folder / "input.json"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        entries = json.loads(path.read_text())["examples"]
        labels = {}
        with tarfile.open(folder / "results/records.tar.gz", "r:gz") as archive:
            for member in archive:
                if not member.isfile() or not member.name.startswith("main/"):
                    continue
                record = json.load(archive.extractfile(member))
                if source == "first_token_case":
                    assert record["manifest_sha256"] == digest
                    maps = [record["maps"][k] for k in ("first_case","simple")]
                else:
                    assert record["main_manifest_sha256"] == digest
                    maps = [record["layers"]["3"]["maps"][k] for k in TEACHERS]
                labels[record["image"]] = (record["question"], np.stack([percentiles(v) for v in maps]))
        assert len(entries) == len(labels) == count
        for e in entries:
            q, y = labels[e["image_id"]]
            assert q == e["question_id"]
            training.append((e,y))
    test = json.loads((HERE / "input.json").read_text())
    train_ids = {e["image_id"] for e,_ in training}
    test_ids = {e["image_id"] for e in test["examples"]}
    assert len(train_ids) == 784 and len(test_ids) == len(test["examples"]) == 400
    assert train_ids <= set(test["excluded"]) and test_ids.isdisjoint(test["excluded"])
    assert len({e["image_sha256"] for e,_ in training} & {e["image_sha256"] for e in test["examples"]}) == 0
    return training, test["examples"]
