"""Score both sides with the same VQAv2 evaluation used in the earlier replication."""
import argparse
import csv
import json
import math
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from prepare import EvalAIAnswerProcessor, sha
from metrics import score, scoring_check

ARMS = {"full": None, **{f"K{k}": k for k in (0, 3, 12, 20, 24)}}


def interval(count, n, level):
    # Invert binomial tails for the Clopper-Pearson interval (pilot N = 80).
    def upper(successes):
        if successes == n:
            return 1.
        low, high = 0., 1.
        for _ in range(55):
            p = (low + high) / 2
            cdf = sum(math.comb(n, i) * p**i * (1-p)**(n-i) for i in range(successes+1))
            if cdf > (1-level)/2:
                low = p
            else:
                high = p
        return (low + high) / 2
    return 1-upper(n-count), upper(count)


def report(directory):
    scoring_check()
    manifest = HERE / "input.json"
    pairs = json.loads(manifest.read_text())["pairs"]
    entries = [e for pair in pairs for e in pair]
    assert len(entries) == len({e["image_id"] for e in entries}) == 160
    records = {}
    digest = sha(manifest)
    normalize = EvalAIAnswerProcessor()
    for left, right in pairs:
        assert left["prompt"] == right["prompt"]
        for e in (left, right):
            q = e["question_id"]
            row = json.loads((directory / "records" / f"{q}.json").read_text())
            assert row["question"] == q and row["image"] == e["image_id"] and row["manifest"] == digest
            assert set(row["arms"]) == set(ARMS)
            assert all(0 < len(v["ids"]) <= 128 for v in row["arms"].values())
            records[q] = row
        assert records[left["question_id"]]["arms"]["K0"]["ids"] == records[right["question_id"]]["arms"]["K0"]["ids"]
    assert len(records) == 160
    outcomes = []
    baseline = []
    stats = {}
    for arm in ARMS:
        predictions = {q: v["arms"][arm]["text"] for q, v in records.items()}
        scores = score(entries, predictions)
        rows = []
        for left, right in pairs:
            a, b = left["question_id"], right["question_id"]
            same = normalize(predictions[a]) == normalize(predictions[b])
            success = scores[a] == scores[b] == 1
            assert not (same and success)
            rows.append(dict(a=a, b=b, arm=arm, score_a=scores[a], score_b=scores[b],
                             both=success, same=same))
        if arm == "full":
            baseline = rows
        n = len(rows)
        lost = sum(f["both"] and not r["both"] for f, r in zip(baseline, rows))
        gained = sum(r["both"] and not f["both"] for f, r in zip(baseline, rows))
        stats[arm] = dict(both=sum(r["both"] for r in rows), pairs=n,
                          mean_vqa_pct=100*sum(scores.values())/len(scores), lost=lost, gained=gained,
                          solved_to_identical=sum(f["both"] and r["same"] for f, r in zip(baseline, rows)),
                          truncated=sum(not v["arms"][arm]["ended_eos"] for v in records.values()))
        outcomes.extend(rows)
    assert stats["K0"]["both"] == 0
    primary = stats["K24"]
    lost, gained, n = primary["lost"], primary["gained"], primary["pairs"]
    loss_ci, gain_ci = (interval(c, n, .975) for c in (lost, gained))
    summary = dict(manifest=digest, arms=stats, full_minus_k24_pp=100*(lost-gained)/n,
                   paired_ci95_pp=[100*(loss_ci[0]-gain_ci[1]), 100*(loss_ci[1]-gain_ci[0])],
                   discordant=lost+gained, discordance_ci95=list(interval(lost+gained, n, .95)))
    with (directory / "per_pair.csv").open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=outcomes[0])
        writer.writeheader()
        writer.writerows(outcomes)
    (directory / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("directory", type=Path)
    report(cli.parse_args().directory)
