# Window-group interaction pilot

Do groups of paper windows (2×2 patches) kept at an early decoder layer contribute
more, or less, than the sum of their single windows? Five selection criteria, three
group sizes, two comparisons, on the 204 TextVQA-400 examples the full model answers
with score 1. Plan: [`docs/superpowers/plans/2026-11-19-window-groups.md`](../../docs/superpowers/plans/2026-11-19-window-groups.md).

## Protocol

| Item | Choice |
|---|---|
| Examples | 204 score-1 examples of `textvqa400/results/2026-11-18`; reference = generated token ids |
| Prompt | Original OCR prompt, `vicuna_v1`, as the paper and the 400 baseline |
| Unit | Paper window: `w = 12r + c` = patches `48r + 2c + {0, 1, 24, 25}` = upstream `get_token_list(2, c+1, r+1)` |
| Intervention | Before layer K keep only the visual tokens of the kept windows; all text kept; original RoPE positions |
| Layers K | 0, 1, 2, 4, 8 |
| Primary comparison | group vs no visual token (the paper's void) |
| Secondary comparison | context + group vs context; context = top 4 eligible windows by single gain |
| Eligible windows | padding fraction ≤ 0.5 (LLaVA pads to square); all 144 singles are still measured |
| Starts | high, median, low (90th percentile) rank of single gain on `p_first` |
| Criteria | spatial (nearest), similar (cosine to the start at the boundary), diverse (greedy max-min cosine), pertinence (attention of the last prompt token in layer K), random × 5 |
| Sizes | 2, 4, 8 windows, nested (prefixes of one order), same start for every criterion |
| Readouts | `p_first` (paper), `lp_first`, `lp_content` (first non-`▁` token), `lp_seq`, `lp_seq_eos`, `tf_match` (all teacher-forced argmax correct) |

Interaction of a group G over base B (empty or the context), for each readout r:
`excess = [r(B ∪ G) − r(B)] − Σ_w [r(B ∪ {w}) − r(B)]`; `excess_vs_random` subtracts the
mean excess of the five random groups with the same example, layer, start and size.

## Files

| File | Role |
|---|---|
| `protocol.py` | windows, padding, ranking, group construction, readouts, interaction (no torch) |
| `prepare.py` | builds `manifest.json` from the 400 baseline (CPU) |
| `model.py` | model loading, example tensors, decoder prefix, batched teacher-forced suffix, pertinence |
| `run.py` | one JSONL record per (example, layer); sharding and resume |
| `probe.py` | numerical and upstream-reproduction checks, margins, time budget |
| `analyze.py` | per-group metrics and aggregate tables with bootstrap intervals (CPU) |
| `probe.pbs`, `run.pbs`, `launch.sh` | cluster jobs |

Tests (CPU, no GPU needed): `python3 -m pytest -q experiments/window_groups`.

## Run on the cluster (repository root, environment of the earlier baselines)

1. **Probe** (≈ 1 h limit): `qsub experiments/window_groups/probe.pbs`.
   Output in `artifacts/window-groups-probe-<job>/`. Check `probe/summary.json`:
   - `failed: 0`. Checks: batched suffix vs `measurement_validity` engine, batch
     invariance, engine vs hooked model, and our `p_first` vs the upstream code path
     (`pruned_config` K + `SIZE/X/Y`) for the void and four windows;
   - `budget`: seconds per example-layer, projected hours, shards, walltime;
   - `context_above_0_9`: how often the context alone already saturates `p_first`
     (if most, reduce `CONTEXT_SIZE` before the main run).
   The job also runs `run.py --limit 1` and `analyze.py` as an end-to-end smoke.
2. **Main run**: `bash experiments/window_groups/launch.sh artifacts/window-groups-probe-<job>`.
   Refuses to launch if a probe check failed or the budget does not fit 07:59:00.
   Freezes the sources in `artifacts/window-groups-main-<timestamp>/source/` and submits
   one job per shard. Resubmit unfinished shards (they resume) with
   `bash experiments/window_groups/launch.sh --resume <main_dir> <HH:MM:SS>`.
3. **Analysis** (CPU): `python3 experiments/window_groups/analyze.py <main_dir> --manifest experiments/window_groups/manifest.json`.
   Writes `group_metrics.csv`, `summary.csv/json`, `completeness.json` and, if
   matplotlib is installed, `excess_by_size.png` to `<main_dir>/analysis/`.

## Record format (`records.jsonl`)

`question_id, layer, reference_ids, width, height, eligible, gains_p_first[144], ranked,
attention[144], context, skipped, groups[], conditions[], seconds`. Each condition is
`{windows, logprobs[T+1], argmax_ok[T+1]}` (reference tokens then EOS); each group is
`{comparison, start_label, start_rank, start_window, criterion, draw, size, windows}`.
Every distinct window set is evaluated once and shared by all groups that use it.

## Caveats

- Groups depend on FP16 single gains; they are stored in the records, never recomputed.
- Teacher forcing reads the model's own answer; there is no free generation.
- With the OCR prompt the answer can be copied from text, so visual effects may be
  smaller than without OCR (earlier `group_interactions` runs dropped OCR).

## Results

The [2026-11-20 run](results/2026-11-20/README.md) (probe `558724`, main run `558795`)
passed all 1575 probe checks and produced all 1020 records. In the primary comparison,
groups are sub-additive: the joint `p_first` gain stays close to the best single
window, so the excess is negative and grows with group size. Spatial groups are the
most redundant. Relative to the top-4 context, the excess is ≈ 0. The aggregate tables
and the compressed raw records are in [`results/2026-11-20`](results/2026-11-20/).
