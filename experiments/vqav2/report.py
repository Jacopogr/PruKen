"""Reconstruct rankings, rescore generations, and summarize the single primary contrast."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from metrics import HERE, KEYS, choices, plan_size, score, scoring_check


def summarize(directory, entries, fingerprint):
    record_dir = directory / "records"
    assert {f.stem for f in record_dir.glob("*.json")} == {str(e["question_id"]) for e in entries}
    preds = {k: {} for k in KEYS}
    rows = []
    truncated = total = 0
    for i, e in enumerate(entries):
        q = e["question_id"]
        r = json.loads((record_dir / f"{q}.json").read_text())
        assert (r["image"], r["question"], r["manifest"]) == (e["image_id"], q, fingerprint)
        assert all(len(r["maps"][k]) == 144 for k in ("B", "C"))
        selected = choices(q, r["maps"])
        assert set(r["arms"]) == set(KEYS) and set(r["arms"].values()) == set(range(len(r["outputs"])))
        assert len(r["outputs"]) == len(set(selected.values()))
        if directory.name == "pilot" and i < 4:
            assert len(r["check_errors"]) == 2 and max(r["check_errors"]) <= .005
        for k, expected in selected.items():
            arm = r["outputs"][r["arms"][k]]
            assert arm["tokens"] == list(expected) and len(set(expected)) == (576 if k == "full" else 72)
            preds[k][q] = arm["text"]
        for arm in r["outputs"]:
            ids = arm["ids"]
            assert 1 <= len(ids) <= 128 and (ids[-1] == 2 or len(ids) == 128)
            truncated += int(ids[-1] != 2)
            total += 1
        rows.append(dict(image=e["image_id"], question=q, answer_type=e["annotation"]["answer_type"],
                         changed=selected["B"] != selected["C"]))
    for k in KEYS:
        values = score(entries, preds[k])
        for r in rows:
            r[k] = values[r["question"]]
    for r in rows:
        r["random_mean"] = np.mean([r[f"random{s}"] for s in range(3)])
    delta = np.array([r["C"] - r["B"] for r in rows])
    n = len(rows)
    draws = np.random.default_rng(2026112504).integers(n, size=(10000, n))
    limits = (100 * np.quantile(delta[draws].mean(axis=1), [.025, .975])).tolist()
    by_type = {}
    for answer_type in ("yes/no", "number", "other"):
        group = [r for r in rows if r["answer_type"] == answer_type]
        if group:
            by_type[answer_type] = dict(n=len(group), difference_pp=100*np.mean([r["C"]-r["B"] for r in group]))
    assert sum(g["n"] for g in by_type.values()) == n
    summary = dict(n=n, stage=directory.name, manifest=fingerprint, generated=total, truncated=truncated,
                   mean_pct={k:100*np.mean([r[k] for r in rows]) for k in ("B","C","random_mean","full")},
                   difference_pp=100*delta.mean(), ci95_pp=limits, improved=int((delta>0).sum()),
                   tied=int((delta==0).sum()), worse=int((delta<0).sum()), changed_sets=sum(r["changed"] for r in rows),
                   answer_type=by_type)
    with (directory / "per_image.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (directory / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    m = summary["mean_pct"]
    lines = [f"# VQAv2 validation · {directory.name}", "",
             f"{n} immagini, LLaVA-1.5-7B, K3/72. Score ufficiale medio in percentuale.", "",
             "| Primo token (B) | Sequenza con EOS (C) | Random, media 3 seed | Completo |",
             "|---:|---:|---:|---:|", f"| {m['B']:.2f} | {m['C']:.2f} | {m['random_mean']:.2f} | {m['full']:.2f} |",
             "", f"C meno B = {summary['difference_pp']:+.2f} pp, IC 95% [{limits[0]:+.2f}, {limits[1]:+.2f}].",
             f"Migliori / pari / peggiori: {summary['improved']} / {summary['tied']} / {summary['worse']}.",
             f"{truncated}/{total} generazioni troncate e incluse."]
    (directory / "RESULTS.md").write_text("\n".join(lines) + "\n")
    return delta


def load_manifest():
    manifest = HERE / "input.json"
    data = json.loads(manifest.read_text())
    entries = data["pilot"] + data["main_pool"]
    assert len(data["pilot"]) == 50 and len(data["main_pool"]) == 600
    assert len({e["image_id"] for e in entries}) == len({e["question_id"] for e in entries}) == 650
    return data, hashlib.sha256(manifest.read_bytes()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    scoring_check()
    data, digest = load_manifest()
    delta = summarize(args.directory / "pilot", data["pilot"], digest)
    plan = plan_size(delta)
    assert plan == json.loads((args.directory / "plan.json").read_text())
    summarize(args.directory / "main", data["main_pool"][:plan["main_n"]], digest)
