# Quartet contributions without reference OCR

New exploratory experiment following the completed [pair study](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/token_interactions/RESULTS.md).
It preserves that experiment's scripts, manifest and outputs.
The exploration completed and passed its audit. See [RESULTS.md](RESULTS.md)
for outcomes and limitations, and [STATUS.md](STATUS.md) for job history. The model receives
**no reference OCR line** in this experiment. Original prompts are retained only
as provenance in the manifest; they are not passed into the model.

## Fixed protocol

Same 200 questions, 199 images, annotation-derived target answers and model
revisions as the pair study. The new prompt consists of the original question
and `Answer the question using a single word or phrase.` after the image marker.
The manifest saves both the source prompt and the exact no-OCR prompt.

For each question, preselect eight disjoint four-token groups using seed
2026111504 and the native question ID:

- Four local 2x2 windows in the original 24x24 patch grid.
- Four dispersed quartets whose members are at least 12 Manhattan grid steps
  apart pairwise. No token is reused among the eight groups for that question.

Keep these candidates fixed at boundaries **0, 8, 16, 24 and 28** (before the
corresponding decoder layer). Use the full 576-patch representation up to the
intervention, without preceding DivPrune. Preserve original RoPE positions and
all text hidden states at the boundary. FP16, no quantization, FlashAttention,
and FP32 probability/log-probability calculations match the verified pair study.
No complete answers are generated: the metric is first reference-answer-token
probability. At late layers, text states still contain earlier image evidence,
even though no OCR transcription is supplied in the prompt.

Evaluate all **16 subsets** of each quartet, plus full-model control. The empty
subset is shared by all groups. Thus eight disjoint groups require
`8 * 15 + 1 empty + 1 full = 122` conditions per question/layer:
**122,000 conditions and 8,000 quartet/depth observations** in the main run.
The five-example technical probe uses one group per geometry at boundaries 0/24:
320 conditions and 20 quartet/depth observations.

## What is measured

For retained visual subset S, f(S) is the fixed target's first-token probability.
All subsets use the same unmodified prefix and fixed text states at the boundary.
Record singleton gains f(i)-f(empty), joint gain f(G)-f(empty), and excess over
additivity `E(G)=f(G)-f(empty)-sum_i[f(i)-f(empty)]`.

A quartet's additive excess can be explained by a pair or triple inside it.
Therefore compute exact inclusion-exclusion terms for every internal pair,
triple and the quartet:

```text
H(S) = sum over T subset of S of (-1)^(|S|-|T|) * f(T)
```

The sum of singleton gains and all pair/triple/quartet terms must reconstruct
the quartet's joint gain. This is checked independently in the output audit.
Also retain the four-way log-probability term and every raw condition.

Retain the earlier fixed descriptive thresholds (not tuned on new outcomes):

- `low_singletons_high_joint`: every singleton gain has magnitude below 1
  probability point, joint gain exceeds 5 points and additive excess exceeds 2.
- `low_all_proper_high_joint`: every nonempty proper subset (including pairs
  and triples) has gain magnitude below 1 point, joint gain exceeds 5 points
  and the pure four-way term exceeds 2.

The second is stricter and distinguishes effects that require the entire quartet.
Neither flag is a formal information-theoretic synergy or significance test.
Inclusion-exclusion terms are response-scale dependent and can amplify numerical
error. Small late-layer terms require precision/perturbation controls.

## Validation and execution

This harness adapts the earlier validated cached-prefix implementation. The
probe independently compares cached versus end-to-end interventions with **each
subset size 0–4** at every probe question/boundary, repeats the quartet, and
checks full-retention logits against the unmodified no-OCR model. Original
positions, visual offset 35, patch count and suffix lengths are verified.
Full-retention checks run at all 1,000 main question/boundary combinations.

From the repository root, using existing assets/environment:

```bash
python3 experiments/group_interactions/test_protocol.py
python3 experiments/group_interactions/prepare.py
qsub experiments/group_interactions/probe.pbs
# Only after the probe passes:
qsub experiments/group_interactions/explore.pbs
```

Preparation uses only the standard library and refuses a changed existing
manifest. CPU tests distinguish additive effects, genuine fourth-order effects,
and a pair-driven group effect; they also verify geometry and exact OCR removal.
The same validated PBS guard verifies exclusive ownership before choosing one
H100 UUID. No node is pinned. Limits: probe 30 minutes, main run two hours.
Exclusive placement reserves the node although only one GPU is used.

Both jobs automatically summarize and audit completed outputs. Main paths:

```text
artifacts/groups-noocr-probe-JOBID/results/
artifacts/groups-noocr-explore-JOBID/results/
```

Outputs include config, raw conditions, `groups.jsonl`, full subset interaction
terms, validations, progress, completion, summary and audit. Source snapshots,
manifest, environment and GPU report are saved at the job root. JSONL is flushed
at each question/boundary; existing result directories cannot be overwritten.
Model weights, images and full raw results remain Git-ignored.

For independent post-run checks:

```bash
python3 experiments/group_interactions/verify.py artifacts/groups-noocr-explore-JOBID/results
```

A successful job requires PBS exit 0, `complete.json` with all expected counts,
and a passed `audit.json`. No-op tolerances are the same fixed tolerances as
before; observed errors are saved, not merely compared against the thresholds.

## Interpretation

Pairs, triples and quartets here are measured under the **same no-OCR prompt**,
so they can be compared within each group without changing the input condition.
However, comparing the overall outcome with the earlier OCR pair experiment
changes both prompt and candidate geometry. Such a comparison cannot attribute
the difference exclusively to OCR removal. A future causal OCR comparison must
reuse exactly these quartets/targets/positions with and without OCR.

These are functional probability effects conditional on the preserved text states,
not measurements of Shannon/PID information or proof of natural shared coding.
No selection uses interaction outcomes, but this is still exploration on the
same 200 questions. New image-disjoint confirmation is needed for specific claims.
Do not treat 8,000 group/depth records as independent observations. A null result
would not exclude larger groups, other candidates or full-answer dependence.

The earlier pair-study groups and thresholds were not modified. The new grouping
is fixed before seeing quartet outcomes. TextVQA prompts/images: Singh et al.,
*Towards VQA Models That Can Read* (2019), CC BY 4.0; sources and model licenses
are recorded in the existing data download guide.

## Matched subset-size analysis

A CPU-only [distributional comparison of sizes 1–4](analysis/README.md) now
includes equal-image weighting, clustered uncertainty, frequency and scale checks,
and exportable figures. It uses the same no-OCR inputs and all subsets of each
quartet; no new model inference was performed.
