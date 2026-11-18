"""Analyze task loss and nonadditivity within the same retained context."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from design import BOOTSTRAP_SEED, BUDGETS, candidate_design, deletion_subsets, retained_after


def responses(row):
    return {
        "textvqa": row["textvqa_score"],
        "first_token": row["first_probability"],
        "weighted_mass": math.exp(row["variant_log_weighted_mass"]),
        "weighted_log_mass": row["variant_log_weighted_mass"],
    }


def summarize_group(context, group, response):
    baseline = response[retained_after(context, ())]
    singles = [response[retained_after(context, [token])] for token in group]
    joint = response[retained_after(context, group)]
    effects = {}
    for metric in baseline:
        losses = [baseline[metric] - single[metric] for single in singles]
        loss = baseline[metric] - joint[metric]
        effects[metric] = {
            "single_losses": losses, "joint_loss": loss,
            "excess": loss - sum(losses),
        }
    score = effects["textvqa"]
    tied_singletons = all(loss == 0 for loss in score["single_losses"])
    return effects, tied_singletons and score["joint_loss"] > 0


def estimate(values, weights):
    values = np.asarray(values, dtype=float)
    lo, hi = np.quantile(weights @ values, [0.025, 0.975])
    return {"mean": float(values.mean()), "ci95": [float(lo), float(hi)]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    manifest_path = args.run / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    raw = args.run / "results"
    cfg = json.loads((raw / "config.json").read_text())
    audit = json.loads((raw / "audit.json").read_text())
    assert audit["status"] == "passed"
    assert cfg["manifest_sha256"] == hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    rows = {}
    timing = {key: 0.0 for key in ("teacher_seconds", "generation_seconds", "variant_seconds")}
    peak = 0
    variant_passes = 0
    for line in (raw / "conditions.jsonl").open():
        row = json.loads(line)
        key = (row["question_id"], row["layer"], tuple(row["kept_visual_tokens"]))
        assert key not in rows
        rows[key] = row
        variant_passes += len(row["answer_variants"])
        for name in timing:
            timing[name] += row[name]
        peak = max(peak, row["peak_allocated_bytes"])
    assert len(rows) == audit["conditions"]
    group_records, decisions, summaries = [], [], []
    examples = manifest["examples"]
    count = len(examples)
    weights = np.random.default_rng(BOOTSTRAP_SEED).multinomial(
        count, np.full(count, 1 / count), size=5000
    ) / count
    for layer in manifest["layers"]:
        for budget in BUDGETS:
            block_decisions, block_groups = [], []
            for example in examples:
                qid = example["question_id"]
                order = example["divprune_order"]
                groups, retained = candidate_design(qid, order)
                assert groups == example["deletion_groups"]
                assert [list(tokens) for tokens in retained] == example["retained_sets"]
                response = {tokens: responses(rows[qid, layer, tokens]) for tokens in retained}
                context = order[:budget]
                context_tokens = retained_after(context, ())
                baseline = response[context_tokens]
                candidates = []
                for group in groups:
                    effects, decoded_event = summarize_group(context, group, response)
                    target = retained_after(context, group)
                    standalone = {
                        metric: sum(response[(token,)][metric] - response[()][metric] for token in group)
                        for metric in ("first_token", "weighted_mass")
                    }
                    record = {
                        "question_id": qid, "image_id": example["image_id"], "layer": layer,
                        "context_budget": budget, "removed_tokens": group,
                        "standalone_first_token_sum": standalone["first_token"],
                        "standalone_weighted_mass_sum": standalone["weighted_mass"],
                        "context_weighted_singleton_loss_sum": sum(effects["weighted_mass"]["single_losses"]),
                        "score": response[target]["textvqa"], "decoded_joint_harm": decoded_event,
                        "effects": effects,
                    }
                    if decoded_event:
                        record["responses_by_deletion"] = [
                            {"removed": subset, "answers": row["generated_text"], **responses(row)}
                            for subset in deletion_subsets(group)
                            for row in [rows[qid, layer, retained_after(context, subset)]]
                        ]
                    candidates.append(record)
                block_groups.extend(candidates)
                choices = {}
                for policy in ("standalone_first_token_sum", "standalone_weighted_mass_sum", "context_weighted_singleton_loss_sum"):
                    choice = min(candidates, key=lambda candidate: candidate[policy])
                    choices[policy] = {"removed_tokens": choice["removed_tokens"], "score": choice["score"]}
                block_decisions.append({
                    "question_id": qid, "layer": layer, "context_budget": budget,
                    "baseline_score": baseline["textvqa"],
                    "uniform_score": sum(item["score"] for item in candidates) / len(candidates),
                    "choices": choices,
                })
            first, weighted, contextual, uniform, baseline = [
                np.array(values, dtype=float)
                for values in [
                    [r["choices"]["standalone_first_token_sum"]["score"] for r in block_decisions],
                    [r["choices"]["standalone_weighted_mass_sum"]["score"] for r in block_decisions],
                    [r["choices"]["context_weighted_singleton_loss_sum"]["score"] for r in block_decisions],
                    [r["uniform_score"] for r in block_decisions],
                    [r["baseline_score"] for r in block_decisions],
                ]
            ]
            delta = weighted - first
            events = [r for r in block_groups if r["decoded_joint_harm"]]
            summaries.append({
                "lead_contrast": budget == 144 and layer == 20, "layer": layer, "context_budget": budget,
                "images": count, "groups": len(block_groups),
                "baseline_score": float(baseline.mean()),
                "loss_vs_context": {
                    name: estimate(baseline - score, weights)
                    for name, score in [("first_token", first), ("weighted_mass", weighted), ("contextual", contextual), ("uniform", uniform)]
                },
                "weighted_minus_first_score": estimate(delta, weights),
                "improved_equal_worse": [int((delta > 0).sum()), int((delta == 0).sum()), int((delta < 0).sum())],
                "changed_decisions": sum(
                    r["choices"]["standalone_first_token_sum"]["removed_tokens"]
                    != r["choices"]["standalone_weighted_mass_sum"]["removed_tokens"] for r in block_decisions
                ),
                "decoded_joint_harm_groups": len(events),
                "decoded_joint_harm_images": len({r["question_id"] for r in events}),
                "weighted_mass_excess": estimate(
                    [np.mean([g["effects"]["weighted_mass"]["excess"] for g in block_groups if g["question_id"] == e["question_id"]])
                     for e in examples], weights),
            })
            group_records.extend(block_groups)
            decisions.extend(block_decisions)
    result = {
        "status": "passed", "conditions": len(rows), "variant_passes": variant_passes,
        "load_seconds": cfg["load_seconds"], "timing": timing, "peak_allocated_gib": peak / 2**30,
        "summaries": summaries,
    }
    for filename, value in [("analysis.json", result), ("groups.json", group_records), ("decisions.json", decisions)]:
        (args.run / filename).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
