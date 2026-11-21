# Verified OCR comparison — 2026-11-16

Job `531007.hpc3-head1.unitn.it` completed on 2026-11-15, PBS exit 0,
**30m16s**, `hpc3-g05-n02`, one H100 NVL under exclusive node placement.
Start 19:25:20 CET, completion registered 19:55:37. The prerequisite probe
`531006` also passed. No further GPU computation, commit or push was performed.

## Validation

200 questions, 199 images, **114,830 conditions**, **8,000 quartet/depth records**,
five boundaries 0/8/16/24/28. All 1,000 full-retention checks have exactly zero
observed logit/probability discrepancy. The CPU audit was repeated and passed.
The OCR probe verified uncached/cached suffixes for subset sizes 0–4.

The paired analysis verifies **every condition's question/image, layer, target
answer/token IDs, visual offset and retained coalition** against no-OCR job
`530920`. All example metadata except prompt is identical. Models, versions,
precision, position policy and thresholds match. The restored OCR strings match
the official question file exactly; no OCR correction or reselection occurred.

## Early criterion comparison

Numbers are **probability points for the first reference-answer token**, not
TextVQA accuracy. Average repeats/questions within image, then weight 199 images
equally. The joint gain is relative to removing all visual tokens at that boundary.

| Criterion, boundary 0 | Joint gain without OCR | Joint gain with OCR | Additive excess with OCR |
|---|---:|---:|---:|
| Uniform | +1.578 | +1.375 | +0.037 |
| Local 2x2 | +1.282 | +1.290 | -1.355 |
| Similar | +1.481 | +1.563 | -0.589 |
| Diverse | +4.628 | **+4.294** | **-1.378** |

With OCR, diverse minus uniform joint gain is **+2.919 pp**, paired image-bootstrap
95% interval **[+1.432, +4.741] pp**. The early selection advantage remains.
Its negative additive excess has interval **[-2.162, -0.683] pp**: individual
gains sum to +5.672 pp, exceeding the quartet's joint +4.294 pp. This does not
support a mean superadditive benefit. Uniform excess is +0.037 pp, interval
[-0.154, +0.268] pp. Local/similar excess means are also negative.

The OCR-minus-no-OCR early joint-gain differences are -0.203 pp (uniform),
+0.008 pp (local), +0.081 pp (similar), -0.333 pp (diverse). All four exploratory
intervals include zero. This does not establish equivalence between OCR modes.

## All measured depths with OCR

| Boundary | Uniform joint gain | Local joint gain | Similar joint gain | Diverse joint gain |
|---|---:|---:|---:|---:|
| 0 | +1.3752 | +1.2900 | +1.5627 | +4.2942 |
| 8 | +0.0450 | -0.0230 | -0.0299 | +0.0861 |
| 16 | +0.0176 | +0.0065 | +0.0079 | +0.0112 |
| 24 | +0.0019 | -0.0033 | -0.0017 | -0.0084 |
| 28 | +0.0019 | +0.0000 | +0.0019 | +0.0020 |

No large late-layer benefit appears. At boundary 8, diverse joint gain decreases
from +0.3718 to +0.0861 pp, paired difference **-0.2858 pp**, interval
[-0.5056, -0.0950] pp. Uniform and local also decrease with pointwise intervals
below zero there; similar's interval crosses zero. These are exploratory contrasts,
not corrected confirmatory tests or evidence of a universal horizon.

## Interaction events

The original event — all |singleton gains| <1 pp, joint gain >5 pp and additive
excess >2 pp — occurs **zero times for every criterion at every depth**. The
stricter event requiring negligible effects for every proper subset is also zero.
Thus the earlier qualitative outcome persists with the official OCR prompt.

Without the negligible-singletons requirement, positive joint/excess events at
boundary 0 are uniform **3/400 (3 images)**, local **3/400 (3 images)**, similar
**7/400 (6 images)** and diverse **9/400 (7 images)**. At boundaries 8/16/24/28
there are none for any criterion. These are descriptive event filters, not
independent trials or significance tests.

Large absolute H4 is not a beneficial event: at boundary 0, |H4| >1 pp occurs
6/400, 15/400, 12/400 and 9/400 times respectively. A few |H4| >1 pp terms also
exist at 24/28, but no corresponding positive joint/excess events. Raw H4 signs,
magnitudes and tails are included in `analysis.json`.

## Baselines and interpretation

Full-model mean target-token probability is **18.682% without OCR vs 18.220%
with OCR**, difference -0.462 pp, interval [-1.058, +0.032] pp. This fixed-target
probability is not generated-answer accuracy. OCR does not uniformly improve
this particular score; source OCR may be incomplete or erroneous.

At boundary 8 the empty-visual baseline is **16.727% without OCR vs 17.786%
with OCR**. Because this baseline also changes, reduced joint gain must be
interpreted as a conditional marginal effect, not simply lower total answer
probability. At deep boundaries, preserved text states have already processed
the image. Empty-visual interventions there are not image-free input runs.

5,000 paired image-cluster bootstrap replicates, seed 2026111602; pointwise
exploratory 95% percentile intervals, no multiplicity correction. Candidate
sampling and numerical error are not covered. The 200 questions were already
used for exploration, so this is not held-out confirmation. Tiny late effects
and high-order cancellation still have numerical limits; exact-zero no-op
checks establish harness consistency, not FP16 accuracy.

**Decision:** keep the paper-style retain-only intervention and first-token
measurement for the main research comparison. These four candidate policies
support an early utility advantage for diversity but do not currently support
the proposed pattern of negligible individual effects rescued by grouping.
Do not infer absence of all shared coding or propose a group-preserving method
solely from these results. The prompt now matches the official OCR condition;
candidate policies, sampled depths and interaction decomposition remain project
extensions, not an exact reproduction of the complete paper experiment suite.

## Runtime, evidence and reproduction

Measured suffix inference **1,633.41 s (27m13s)**, median condition **13.40 ms**,
maximum reported inference allocation **13.69 GiB**, model loading **3.23 s**.
No selection was recomputed. The generic `analysis.json` timing fields
`selector_load_seconds` / `selection_seconds` come from the inherited selection
manifest and describe the preceding no-OCR run; do not count them in this OCR
run. `paired_analysis.json` records the actual OCR timing with selection cost 0.

At fixed candidates/depths, linear extrapolation gives about **2.3 h suffix
inference / 2.5 h total for 1,000 questions**, subject to prompt lengths, overlap
and I/O. This is not a measured larger-run benchmark.

Raw results: `artifacts/representation-groups-ocr-explore-531007.hpc3-head1.unitn.it/`.
Compact files here: frozen `manifest.json`, `analysis.json`, `paired_analysis.json`,
`run_config.json`, `audit.json`, `SHA256SUMS`. All examples/coalitions and raw input
hashes are preserved; large condition files remain Git-ignored.

```bash
module load Python/3.11.3-GCCcore-12.3.0
python3 experiments/group_interactions/verify.py \
  artifacts/representation-groups-ocr-explore-531007.hpc3-head1.unitn.it/results \
  --manifest experiments/representation_groups_ocr/manifest.json
OPENBLAS_NUM_THREADS=1 artifacts/analysis-env/bin/python \
  experiments/representation_groups/analyze.py \
  artifacts/representation-groups-ocr-explore-531007.hpc3-head1.unitn.it \
  --output experiments/representation_groups_ocr/analysis.json
OPENBLAS_NUM_THREADS=1 artifacts/analysis-env/bin/python \
  experiments/representation_groups_ocr/compare.py \
  artifacts/representation-groups-explore-530920.hpc3-head1.unitn.it \
  artifacts/representation-groups-ocr-explore-531007.hpc3-head1.unitn.it \
  --output experiments/representation_groups_ocr/paired_analysis.json
```
