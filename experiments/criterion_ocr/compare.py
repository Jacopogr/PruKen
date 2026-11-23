"""Audit raw rankings and generations and bootstrap the within-image interaction."""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np
from cohort import ARMS, HERE, load_pairs, split_prompt

sys.path.insert(0, str(HERE.parent / "criterion_budget"))
from analyze import TextVQAAccuracyEvaluator, paired
from design import ranking


def compare(directory):
    entries, historical = load_pairs()
    scorer = TextVQAAccuracyEvaluator()
    rows = []
    truncated = {"on": 0, "off": 0}
    for name, subset in [("ocr_control", entries[:4]), ("without_ocr", entries)]:
        expected = {str(e["question_id"]) for e in subset}
        assert {p.stem for p in (directory / name).glob("*.json")} == expected
    for i, e in enumerate(entries):
        q = e["question_id"]
        on = historical[q]
        if i < 4:
            replay = json.loads((directory / "ocr_control" / f"{q}.json").read_text())
            assert (replay["prompt"], replay["condition"], replay["image"], replay["question"]) == (
                e["prompt"], "ocr_control", e["image_id"], q)
            assert all(replay["arms"][k] == on["arms"][k] for k in ARMS.values())
        off = json.loads((directory / "without_ocr" / f"{q}.json").read_text())
        prompt, has_ocr = split_prompt(e)
        assert (off["prompt"], off["condition"], off["image"], off["question"]) == (
            prompt, "without_ocr", e["image_id"], q)
        scores = scorer._compute_answer_scores(e["reference_answers"])
        row = dict(question=q, image=e["image_id"], has_ocr=has_ocr)
        for label, record in [("on", on), ("off", off)]:
            unique = {}
            for name, key in ARMS.items():
                arm = record["arms"][key]
                maps = record["maps"][key]
                assert len(maps) == 144 and arm["tokens"] == sorted(ranking(maps)[:72])
                assert arm["score"] == scores.get(scorer.answer_processor(arm["text"]), 0.)
                ids = arm["ids"]
                assert 1 <= len(ids) <= 128 and (ids[-1] == 2 or len(ids) == 128)
                tokens = tuple(arm["tokens"])
                if tokens in unique:
                    assert unique[tokens] == arm
                unique[tokens] = arm
                row[f"{name}_{label}"] = arm["score"]
            truncated[label] += sum(arm["ids"][-1] != 2 for arm in unique.values())
        rows.append(row)
    scores = {k: np.array([r[k] for r in rows]) for k in ("B_on", "C_on", "B_off", "C_off")}
    gain_on = scores["C_on"] - scores["B_on"]
    gain_off = scores["C_off"] - scores["B_off"]
    delta = gain_off - gain_on
    rng = np.random.default_rng(2026112304)
    draws = rng.integers(len(rows), size=(10000, len(rows)))
    nonempty = delta[[r["has_ocr"] for r in rows]]
    contrasts = {"interaction": paired(delta, draws), "CB_on": paired(gain_on, draws),
                 "CB_off": paired(gain_off, draws),
                 "interaction_nonempty": paired(nonempty, rng.integers(len(nonempty), size=(10000, len(nonempty))))}
    means = {k: 100 * v.mean() for k, v in scores.items()}
    summary = dict(images=len(rows), nonempty=len(nonempty), means_pct=means, contrasts=contrasts,
                   unique_generations_truncated=truncated)
    (directory / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    with (directory / "per_image.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    lines = ["# OCR e criterio di sequenza a K3/72", "",
             "384 immagini appaiate, quattro controlli con OCR riprodotti. Score ufficiale TextVQA.",
             "", "| Prompt | B, primo token (%) | C, sequenza ed EOS (%) |",
             "|---|---:|---:|"]
    for label, key in [("Con OCR", "on"), ("Senza OCR", "off")]:
        lines.append(f"| {label} | {means['B_'+key]:.2f} | {means['C_'+key]:.2f} |")
    lines += ["", "| Contrasto | Differenza (pp) | IC appaiato 95% |", "|---|---:|---:|"]
    for key, label in [("interaction", "Interazione primaria, senza meno con OCR"),
                       ("CB_on", "C − B con OCR"), ("CB_off", "C − B senza OCR"),
                       ("interaction_nonempty", "Interazione sulle 371 righe OCR con testo")]:
        d = contrasts[key]
        lo, hi = d["ci95_pp"]
        lines.append(f"| {label} | {d['mean_pp']:+.2f} | [{lo:+.2f}, {hi:+.2f}] |")
    (directory / "RESULTS.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("directory", type=Path)
    compare(cli.parse_args().directory)
