"""Locked OCR cohort and paired prompt transformation."""
import hashlib
import json
from pathlib import Path
import tarfile

HERE = Path(__file__).resolve().parent
CASE = HERE.parent / "first_token_case"
MANIFEST = CASE / "input.json"
ARCHIVE = CASE / "results/records.tar.gz"
MANIFEST_SHA = "ecea00d9d4e49dbf48e26e2a30913ece16b541ab5a77b30e7dd438f803c1444d"
ARCHIVE_SHA = "c1f31647659a09598cf984babe3c6307630d216d6580e7c8f8bb34d9b1758bdc"
ARMS = {"B": "first_case", "C": "simple"}


def split_prompt(entry):
    question, ocr, instruction = entry["prompt"].split("\n")
    assert question.strip() and ocr.startswith("Reference OCR token:")
    assert instruction == "Answer the question using a single word or phrase."
    return question + "\n" + instruction, bool(ocr.partition(":")[2].strip())


def load_pairs():
    assert hashlib.sha256(MANIFEST.read_bytes()).hexdigest() == MANIFEST_SHA
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == ARCHIVE_SHA
    entries = json.loads(MANIFEST.read_text())["examples"]
    with tarfile.open(ARCHIVE, "r:gz") as archive:
        records = {r["question"]: r for m in archive if m.isfile() and m.name.startswith("main/")
                   for r in [json.load(archive.extractfile(m))]}
    assert len(entries) == len(records) == len({e["image_id"] for e in entries}) == 384
    assert set(records) == {e["question_id"] for e in entries}
    assert sum(split_prompt(e)[1] for e in entries) == 371
    for e in entries:
        r = records[e["question_id"]]
        assert (r["image"], r["manifest_sha256"]) == (e["image_id"], MANIFEST_SHA)
    return entries, records
