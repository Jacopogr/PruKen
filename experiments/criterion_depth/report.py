"""Audit masks and official answer credits before computing paired contrasts."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "criterion_budget"))
from analyze import TextVQAAccuracyEvaluator, paired
from design import FULL, read
from conditions import DEPTHS, selections
sys.path.insert(0, str(HERE.parent / "criterion_ocr"))
from cohort import load_pairs


def summarize(rows):
    n = len(rows)
    draws = np.random.default_rng(2026112502).integers(n, size=(10000, n))
    full = np.array([r["full"] for r in rows])
    gains, curves = {}, {}
    for layer in DEPTHS:
        s = {key: np.array([r[f"{layer}/{key}"] for r in rows]) for key in ("B", "C", "random", "empty")}
        gains[layer] = s["C"] - s["B"]
        contrasts = {"C-B": gains[layer], "C-random": s["C"] - s["random"],
                     "B-random": s["B"] - s["random"], "random-empty": s["random"] - s["empty"],
                     "full-empty": full - s["empty"]}
        curves[layer] = dict(means_pct={k: float(100*v.mean()) for k, v in s.items()},
                             contrasts={k: paired(v, draws) for k, v in contrasts.items()})
    return dict(images=n, full_pct=float(100*full.mean()), primary=paired(gains[24] - gains[3], draws),
                k24_loss_upper_below_2pp=curves[24]["contrasts"]["full-empty"]["ci95_pp"][1] < 2,
                by_layer=curves)


def analyze(directory):
    manifest = HERE / "input.json"
    entries = read(manifest)["examples"]
    digest = hashlib.sha256(manifest.read_bytes()).hexdigest()
    prior, historical = load_pairs()
    for folder, group in [("main", entries), ("checks", prior[:24])]:
        assert {f.stem for f in (directory / folder).glob("*.json")} == {str(e["question_id"]) for e in group}
    for e in prior[:24]:
        q = e["question_id"]
        check = read(directory / "checks" / f"{q}.json")
        assert (check["question"], check["image"], check["main_manifest_sha256"]) == (q, e["image_id"], digest)
        assert len(check["k24_errors"]) == 2 and max(check["k24_errors"]) <= .005
        for key, old in [("B", "first_case"), ("C", "simple")]:
            assert check["layers"]["3"]["arms"][key] == historical[q]["arms"][old]
    assert len({e["image_id"] for e in entries}) == len(entries) == 400
    evaluator = TextVQAAccuracyEvaluator()
    rows = []
    truncated = conditions = 0
    for e in entries:
        q = e["question_id"]
        record = read(directory / "main" / f"{q}.json")
        assert (record["question"], record["image"], record["main_manifest_sha256"]) == (q, e["image_id"], digest)
        assert set(record["layers"]) == set(map(str, DEPTHS))
        scores = evaluator._compute_answer_scores(e["reference_answers"])

        def audit(arm, tokens):
            assert arm["tokens"] == list(tokens)
            assert len(tokens) == len(set(tokens)) and set(tokens).issubset(FULL)
            assert arm["score"] == scores.get(evaluator.answer_processor(arm["text"]), 0.)
            ids = arm["ids"]
            assert 1 <= len(ids) <= 128 and (ids[-1] == 2 or len(ids) == 128)
            return ids[-1] != 2

        full = record["full"]
        truncated += audit(full, FULL)
        conditions += 1
        row = dict(question=q, image=e["image_id"], full=full["score"])
        for layer in DEPTHS:
            data = record["layers"][str(layer)]
            maps, arms = data["maps"], data["arms"]
            assert set(maps) == {"B", "C"} and all(len(v) == 144 for v in maps.values())
            selected = selections(q, maps)
            assert arms.keys() == selected.keys()
            unique = {}
            for key, tokens in selected.items():
                arm = arms[key]
                assert len(tokens) == (0 if key == "empty" else 72)
                cut = audit(arm, tokens)
                if tokens in unique:
                    assert unique[tokens] == arm
                else:
                    unique[tokens] = arm
                    truncated += cut
                row[f"{layer}/{key}"] = arm["score"]
            conditions += len(unique)
            row[f"{layer}/random"] = np.mean([arms[f"random{i}"]["score"] for i in range(3)])
        rows.append(row)
    result = dict(**summarize(rows), job=directory.name, checks=24,
                  unique_generations=conditions, truncated=truncated)
    (directory / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    with (directory / "per_image.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    def display(d):
        lo, hi = d["ci95_pp"]
        return f"{d['mean_pp']:+.2f} [{lo:+.2f}, {hi:+.2f}]"

    lines = ["# Criterio di sequenza da K3 a K24 su TextVQA", "",
             f"Contrasto primario (C − B a K24) − (C − B a K3) in pp con IC appaiato 95%: {display(result['primary'])}.",
             "", f"400 immagini con OCR. Score completo {result['full_pct']:.2f}%. "
             f"24 controlli storici superati. {truncated} generazioni troncate su {conditions}.",
             "", "| K | Primo token B (%) | Sequenza C (%) | Random (%) | Vuoto (%) | C − B (pp, IC 95%) | Completo − vuoto (pp, IC 95%) |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for k, layer in result["by_layer"].items():
        m, c = layer["means_pct"], layer["contrasts"]
        lines.append(f"| {k} | {m['B']:.2f} | {m['C']:.2f} | {m['random']:.2f} | {m['empty']:.2f} | "
                     f"{display(c['C-B'])} | {display(c['full-empty'])} |")
    (directory / "RESULTS.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("directory", type=Path)
    analyze(cli.parse_args().directory)
