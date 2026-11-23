"""Offline risk routing at fixed patch budget, with an image-disjoint holdout."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "criterion_budget"
N_TRAIN, N_FULL = 216, 24


def features(prompt):
    question, ocr, instruction = prompt.splitlines()
    assert ocr.startswith("Reference OCR token:") and instruction == "Answer the question using a single word or phrase."
    transcription = ocr.partition(":")[2].strip()
    return np.log1p([len(question.split()), len(transcription)])


def predict(x_train, y_train, x_eval):
    center, scale = x_train.mean(axis=0), x_train.std(axis=0)
    assert np.all(scale > 0)
    x = np.column_stack([np.ones(len(x_train)), (x_train - center) / scale])
    beta = np.zeros(x.shape[1])
    penalty = np.diag([0., 1., 1.])
    for _ in range(50):
        p = 1 / (1 + np.exp(-(x @ beta)))
        grad = x.T @ (p - y_train) + penalty @ beta
        hessian = x.T @ ((p * (1 - p))[:, None] * x) + penalty
        step = np.linalg.solve(hessian, grad)
        beta -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    else:
        raise RuntimeError("Logistic fit failed to converge")
    return 1 / (1 + np.exp(-(beta[0] + ((x_eval - center) / scale) @ beta[1:])))


def main():
    manifest = SOURCE / "input.json"
    score_file = SOURCE / "results/per_image.csv"
    examples = json.loads(manifest.read_text())["examples"]
    with score_file.open() as f:
        rows = list(csv.DictReader(f))
    by_image = {r["image"]: r for r in rows}
    assert len(by_image) == len(rows) == len(examples) == len({e["image_id"] for e in examples}) == 336
    examples.sort(key=lambda e: hashlib.sha256(("pruning-risk-v1:" + e["image_id"]).encode()).digest())
    x, full, pruned = [], [], []
    for e in examples:
        row = by_image[e["image_id"]]
        assert str(e["question_id"]) == row["question"]
        x.append(features(e["prompt"]))
        full.append(float(row["3/full"]))
        pruned.append([float(row[f"3/72/random{s}"]) for s in range(3)])
    x, full, pruned = map(np.array, (x, full, pruned))
    assert np.all((pruned >= 0) & (pruned <= 1)) and np.all((full >= 0) & (full <= 1))
    harm = (pruned < full[:, None]).mean(axis=1)
    risk = predict(x[:N_TRAIN], harm[:N_TRAIN], x[N_TRAIN:])
    full, pruned, harm = full[N_TRAIN:], pruned[N_TRAIN:].mean(axis=1), harm[N_TRAIN:]
    n = len(risk)
    assert n == 120
    # Array index is the preassigned label-independent tie breaker.
    order = np.lexsort((np.arange(n), -risk))
    selected = np.zeros(n, dtype=bool)
    selected[order[:N_FULL]] = True
    quota = N_FULL / n
    gain = full - pruned
    policy = pruned + selected * gain
    baseline = pruned + quota * gain
    draws = np.random.default_rng(2026112305).integers(n, size=(10000, n))
    # Reapply the same capacity rule within each resampled batch.
    rankings = np.lexsort((draws, -risk[draws]), axis=1)
    chosen = np.take_along_axis(draws, rankings[:, :N_FULL], axis=1)
    bootstrap = quota * (gain[chosen].mean(axis=1) - gain[draws].mean(axis=1))
    lo, hi = 100 * np.quantile(bootstrap, [.025, .975])
    result = dict(train=N_TRAIN, evaluation=n, full_slots=N_FULL, mean_patches=72 + quota * (576 - 72),
                  policy_pct=100 * policy.mean(), random_allocation_pct=100 * baseline.mean(),
                  difference_pp=100 * (policy-baseline).mean(), ci95_pp=[lo, hi],
                  harm_pct_selected=100 * harm[selected].mean(), harm_pct_batch=100 * harm.mean(),
                  source_sha256={str(p.relative_to(SOURCE)): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in (manifest, score_file)})
    (HERE / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    with (HERE / "holdout.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["image", "question", "predicted_risk", "full_selected", "observed_harm_fraction",
                         "full_score", "mean_pruned_score"])
        for e, p, s, h, a, b in zip(examples[N_TRAIN:], risk, selected, harm, full, pruned, strict=True):
            writer.writerow([e["image_id"], e["question_id"], p, int(s), h, a, b])
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
