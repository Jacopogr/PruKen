"""CPU-only, image-paired analysis of the frozen measurement calibration.

All intervals are exploratory pointwise percentile image bootstrap intervals.
The known case is never included in calibration estimates. Probability metrics
remain fractions in JSON; reporting converts them to percentage points.
"""
import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
import shutil
import tempfile

import numpy as np

METRICS = ["first_probability", "mean_reference_log_probability",
           "mean_nonboundary_log_probability", "teacher_forced_mean_probability",
           "textvqa_score", "reference_log_probability"]
KINDS = ["uniform", "diverse", "question_top"]
SEED = 2026111701


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def estimate(x, weights):
    x = np.asarray(x, dtype=float)
    assert np.isfinite(x).all()
    lo, hi = np.quantile(weights @ x, [.025, .975], axis=0)
    return dict(mean=float(x.mean()), ci95=[float(lo), float(hi)])


def metrics(rows):
    return {m: float(np.mean([r[m] for r in rows])) for m in METRICS}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("run", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--skip-plots", action="store_true", help="Recompute numeric exports without rebuilding Matplotlib's font cache/figures")
    a = p.parse_args()
    out = a.output
    out.mkdir(parents=True, exist_ok=True)
    raw = a.run / "results"
    manifest = json.loads((a.run / "manifest.json").read_text())
    cfg = json.loads((raw / "config.json").read_text())
    audit = json.loads((raw / "audit.json").read_text())
    assert audit["status"] == "passed" and audit["conditions"] == 17770
    rows = [json.loads(line) for line in (raw / "conditions.jsonl").open()]
    assert len(rows) == audit["conditions"]
    lookup = {(r["question_id"], r["layer"], tuple(r["kept_visual_tokens"])): r for r in rows}
    assert len(lookup) == len(rows)
    examples = manifest["examples"] + manifest["diagnostic_examples"]
    assert len({e["image_id"] for e in examples}) == 41
    layers = cfg["layers"]
    groups = []
    for e in examples:
        qid = e["question_id"]
        for layer in layers:
            empty = lookup[qid, layer, ()]
            for g in e["groups"]:
                tokens = tuple(sorted(g["tokens"]))
                joint = lookup[qid, layer, tokens]
                single = [lookup[qid, layer, (t,)] for t in tokens]
                effects = {}
                for m in METRICS:
                    gain = joint[m] - empty[m]
                    excess = gain - sum(r[m] - empty[m] for r in single)
                    h4 = sum((-1)**(4-n) * lookup[qid, layer, subset][m]
                             for n in range(5) for subset in combinations(tokens, n))
                    effects[m] = dict(gain=gain, excess=excess, h4=h4)
                max_single = max(abs(r["first_probability"] - empty["first_probability"]) for r in single)
                flag = (max_single < .01 and effects["first_probability"]["gain"] > .05
                        and effects["first_probability"]["excess"] > .02)
                groups.append(dict(question_id=qid, image_id=e["image_id"], layer=layer,
                    initial_boundary=e["initial_boundary"], diagnostic_only=e["diagnostic_only"],
                    kind=g["kind"], repeat=g["repeat"], tokens=list(tokens), effects=effects,
                    max_abs_single_first_gain=max_single, original_first_token_event=flag,
                    generated_text=joint["generated_text"], textvqa_score=joint["textvqa_score"],
                    empty_generated_text=empty["generated_text"], empty_score=empty["textvqa_score"]))
    assert len(groups) == 1210
    (out / "group_effects.jsonl").write_text("".join(json.dumps(g, allow_nan=False) + "\n" for g in groups))
    selected = []
    for e in examples:
        for layer in layers:
            for tokens in [(), tuple(range(576))] + [tuple(sorted(g["tokens"])) for g in e["groups"]]:
                r = lookup[e["question_id"], layer, tokens]
                selected.append({k: r[k] for k in ["question_id", "initial_boundary", "diagnostic_only", "layer",
                    "target_answer", "reference_token_ids", "generated_text", "generated_token_ids",
                    "free_running_reference_coverage"] + METRICS} | {"kept_visual_tokens": list(tokens) if len(tokens) < 576 else "full"})
    (out / "selected_answers.jsonl").write_text("".join(json.dumps(r) + "\n" for r in selected))
    summaries, contrasts, controls, disagreements, ranking, strata = [], [], [], [], [], []
    free_prefix = []
    for boundary, name in [(True, "initial_boundary"), (False, "other_initial_token")]:
        es = [e for e in manifest["examples"] if e["initial_boundary"] == boundary]
        ids = sorted(e["question_id"] for e in es)
        assert len(ids) == 20
        weights = np.random.default_rng(SEED + int(boundary)).multinomial(20, np.full(20, .05), size=5000) / 20
        relevant = [r for r in rows if not r["diagnostic_only"] and r["initial_boundary"] == boundary]
        full = [lookup[qid, 0, tuple(range(576))] for qid in ids]
        strata.append(dict(stratum=name, images=20, conditions=len(relevant),
            reference_lengths=[len(e["reference_token_ids"]) for e in es],
            incomplete_free_prefix_conditions=sum(r["free_running_reference_coverage"] < 1 for r in relevant),
            full_score_positive=sum(r["textvqa_score"] > 0 for r in full),
            full_score_one=sum(r["textvqa_score"] == 1 for r in full),
            full_case_only_difference=[r["question_id"] for r in full if r["generated_text"] != r["target_answer"]
                                      and r["generated_text"].casefold() == r["target_answer"].casefold()],
            max_prefill_parallel_probability_error=max(r["first_prefill_vs_teacher_probability_error"] for r in relevant)))
        arrays = {}
        for layer in layers:
            full = [lookup[qid, layer, tuple(range(576))] for qid in ids]
            empty = [lookup[qid, layer, ()] for qid in ids]
            controls.append(dict(stratum=name, layer=layer, full=metrics(full), empty=metrics(empty),
                full_minus_empty={m: estimate([f[m]-z[m] for f,z in zip(full,empty)], weights) for m in METRICS}))
            for kind in KINDS:
                gs = [g for g in groups if g["question_id"] in ids and g["layer"] == layer and g["kind"] == kind]
                assert len(gs) == 40
                values = {}
                for metric in METRICS:
                    values[metric] = {}
                    for effect in ["gain", "excess", "h4"]:
                        x = np.array([np.mean([g["effects"][metric][effect] for g in gs if g["question_id"] == qid]) for qid in ids])
                        arrays[layer, kind, metric, effect] = x
                        values[metric][effect] = estimate(x, weights)
                summaries.append(dict(stratum=name, layer=layer, kind=kind, images=20, groups=40, metrics=values))
                eligible = []
                for g in gs:
                    joint = lookup[g["question_id"],layer,tuple(g["tokens"])]
                    zero = lookup[g["question_id"],layer,()]
                    if joint["free_running_reference_coverage"] == zero["free_running_reference_coverage"] == 1:
                        eligible.append((g["question_id"],joint["free_running_reference_mean_probability"]-zero["free_running_reference_mean_probability"]))
                eligible_ids = sorted({qid for qid,_ in eligible})
                free_prefix.append(dict(stratum=name,layer=layer,kind=kind,
                    fully_covered_pairs=len(eligible),eligible_images=len(eligible_ids),
                    image_weighted_gain=float(np.mean([np.mean([v for q,v in eligible if q==qid]) for qid in eligible_ids])) if eligible_ids else None,
                    note="Both empty and quartet must cover the whole reference. Outcome-dependent subset; not comparable as the fixed 20-image estimand or exact Appendix 12 replication."))
                for cutoff in [0., .01]:
                    active = [g for g in gs if g["effects"]["first_probability"]["gain"] > cutoff]
                    disagreements.append(dict(stratum=name, layer=layer, kind=kind, first_gain_threshold=cutoff,
                        groups=len(active), images=len({g["image_id"] for g in active}),
                        reference_mean_gain_nonpositive=sum(g["effects"]["mean_reference_log_probability"]["gain"] <= 0 for g in active),
                        nonboundary_mean_gain_nonpositive=sum(g["effects"]["mean_nonboundary_log_probability"]["gain"] <= 0 for g in active),
                        answer_score_improved=sum(g["effects"]["textvqa_score"]["gain"] > 0 for g in active),
                        answer_score_same=sum(g["effects"]["textvqa_score"]["gain"] == 0 for g in active),
                        answer_score_worse=sum(g["effects"]["textvqa_score"]["gain"] < 0 for g in active)))
            for kind in KINDS[1:]:
                contrasts.append(dict(stratum=name, layer=layer, comparison=kind+"-uniform",
                    metrics={m: estimate(arrays[layer,kind,m,"gain"] - arrays[layer,"uniform",m,"gain"],weights) for m in METRICS}))
            # Within-image rank agreement among six candidates, with explicit ties.
            # Exact ties are descriptive, not a claim about numerical significance.
            for other in METRICS[1:-1]:
                per_image = []
                for qid in ids:
                    gs = [g for g in groups if g["question_id"] == qid and g["layer"] == layer]
                    c = Counter()
                    for g,h in combinations(gs,2):
                        d1 = g["effects"]["first_probability"]["gain"] - h["effects"]["first_probability"]["gain"]
                        d2 = g["effects"][other]["gain"] - h["effects"][other]["gain"]
                        c["tied" if d1 == 0 or d2 == 0 else "concordant" if d1*d2 > 0 else "discordant"] += 1
                    per_image.append(dict(question_id=qid, **{k:c[k] for k in ["tied","concordant","discordant"]}))
                ranking.append(dict(stratum=name,layer=layer,other_metric=other,per_image=per_image,
                    counts={k:sum(x[k] for x in per_image) for k in ["tied","concordant","discordant"]}))
    # Full retention must be invariant across intervention locations.
    for e in examples:
        full = [lookup[e["question_id"], layer, tuple(range(576))] for layer in layers]
        assert all(r["generated_token_ids"] == full[0]["generated_token_ids"] for r in full)
        assert all(all(r[m] == full[0][m] for m in METRICS) for r in full)
    timing = {k: sum(r[k] for r in rows) for k in ["teacher_seconds", "generation_seconds"]}
    timing.update(load_seconds=cfg["load_seconds"], job_wall_seconds=2927,
        mean_condition_seconds=sum(timing.values())/len(rows),
        peak_allocated_gib=max(r["peak_allocated_bytes"] for r in rows)/2**30,
        max_generated_tokens=max(len(r["generated_token_ids"]) for r in rows),
        generation_truncated=sum(r["generation_truncated"] for r in rows))
    calibration_rows = [r for r in rows if not r["diagnostic_only"]]
    per_image_time = sum(r["teacher_seconds"]+r["generation_seconds"] for r in calibration_rows)/40
    timing["calibration_seconds_per_image"] = per_image_time
    timing["linear_projection_hours"] = {str(n): per_image_time*n/3600 for n in [200,500]}
    report = dict(job=cfg["pbs_job"],seed=SEED,bootstrap_replicates=5000,
        inference="Exploratory pointwise paired image bootstrap; 20 images per stratum, known case excluded; no multiplicity correction or held-out confirmation.",
        timing=timing,strata=strata,group_summaries=summaries,paired_policy_contrasts=contrasts,
        controls=controls,first_gain_disagreement=disagreements,within_image_ranking=ranking,
        full_coverage_free_prefix_comparisons=free_prefix,
        calibration_events=[g for g in groups if not g["diagnostic_only"] and g["original_first_token_event"]],
        diagnostic_groups=[g for g in groups if g["diagnostic_only"]],
        raw_hashes={str(path.relative_to(a.run)):hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in [raw/"conditions.jsonl",raw/"validations.json",a.run/"manifest.json"]})
    dump(out/"analysis.json",report)
    for name in ["config.json","audit.json","complete.json","validations.json"]:
        shutil.copyfile(raw/name,out/name)
    if not a.skip_plots:
        make_plot(report,out)
    print(json.dumps(dict(timing=timing,strata=strata,calibration_events=report["calibration_events"]),indent=2))


def make_plot(report,out):
    os.environ.setdefault("MPLCONFIGDIR", tempfile.mkdtemp(prefix="pruken-mpl-"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,3,figsize=(12,7),sharex=True)
    labels=[("first_probability","First reference token gain (pp)",100),
            ("mean_reference_log_probability","Mean reference log-likelihood gain\n(nats/token)",1),
            ("textvqa_score","Generated TextVQA score gain (pp)",100)]
    for i,stratum in enumerate(["initial_boundary","other_initial_token"]):
        for j,(metric,label,scale) in enumerate(labels):
            ax=axes[i,j]
            for kind in KINDS:
                ss=[r for r in report["group_summaries"] if r["stratum"]==stratum and r["kind"]==kind]
                x=[r["layer"] for r in ss]
                y=[scale*r["metrics"][metric]["gain"]["mean"] for r in ss]
                lo=[scale*r["metrics"][metric]["gain"]["ci95"][0] for r in ss]
                hi=[scale*r["metrics"][metric]["gain"]["ci95"][1] for r in ss]
                line,=ax.plot(x,y,"o-",label=kind,markersize=3)
                ax.fill_between(x,lo,hi,color=line.get_color(),alpha=.10)
            ax.axhline(0,color="gray",lw=.6)
            ax.set_title(("Initial boundary (20 images)" if i==0 else "Other initial token (20 images)")+"\n"+label,fontsize=10)
            ax.set_xticks([0,8,16,24,28]);ax.set_xlabel("Intervention boundary")
            ax.ticklabel_format(axis="y",style="sci",scilimits=(-2,3))
    axes[0,0].legend(fontsize=8)
    fig.suptitle("Four retained visual tokens vs empty visual suffix; official OCR prompt\nExploratory pointwise 95% image bootstrap intervals; independent y scales",fontsize=11)
    fig.tight_layout()
    for suffix in ["png","pdf","svg"]:fig.savefig(out/f"depth_profiles.{suffix}",dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
