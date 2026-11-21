# Completed candidate comparison — 2026-11-15

Job `530920.hpc3-head1.unitn.it` completed with PBS exit 0 on
`hpc3-g05-n02`, one H100 NVL (95,830 MiB) under an exclusive node allocation.
Start 18:40:12 CET, scheduler walltime **30m37s**. The preparatory probe
`530919` also passed (1m11s). No commit, push or further GPU job was performed.

## Verified scope

- 200 questions, 199 images, four criteria, two quartets per criterion/question,
  five boundaries: **8,000 quartet/depth records**.
- **114,830 unique conditions**: overlapping coalitions are intentionally reused.
  All 16 subsets of every quartet are present; fewer than 122,000 conditions
  reflects overlap, not missing work.
- Repeated CPU audit passes. All 1,000 full-retention checks have exactly zero
  observed logit/probability discrepancy. The probe also checked uncached suffixes.
- The first five candidate examples, including cosine hashes and all metadata,
  reproduce exactly between the independent probe and main selection runs.
- FP16, no quantization, FP32 probability/log-probability, original RoPE positions,
  no reference OCR, fixed target first-answer token. Package/model revisions match
  the earlier experiments; see the saved config and manifest.

## Main observation

All numbers below are **probability points, not answer accuracy**. Average repeats
and questions within each image, then give all 199 images equal weight.

| Boundary 0 criterion | Joint gain over empty visual set | Excess over singleton additivity | Mean absolute H4 |
|---|---:|---:|---:|
| Uniform | +1.578 | +0.052 | 0.087 |
| Local 2x2 | +1.282 | -0.987 | 0.361 |
| Similar | +1.481 | -0.517 | 0.117 |
| Diverse | **+4.628** | **-1.553** | 0.115 |

Diverse minus uniform joint gain is **+3.050 pp**, paired image-bootstrap 95%
interval **[+1.543, +4.909] pp**. This supports an exploratory early selection
advantage under this intervention. It does **not** establish synergistic coding:
the sum of diverse singleton gains is +6.180 pp, exceeding its joint +4.628 pp.
Its excess has interval [-2.492, -0.711] pp. Uniform excess has interval
[-0.129, +0.236] pp, and no positive mean excess is established there either.
First-token log gains at boundary 0 are +0.0614 nats (uniform), +0.0048 (local),
-0.0198 (similar), +0.3457 (diverse); thus some response-scale dependence remains.
These are descriptive log means, without separate log-gain confidence intervals.

## Depth

| Boundary | Uniform joint gain | Local joint gain | Similar joint gain | Diverse joint gain |
|---|---:|---:|---:|---:|
| 0 | +1.5777 | +1.2817 | +1.4813 | +4.6276 |
| 8 | +0.2504 | +0.1596 | -0.0058 | +0.3718 |
| 16 | +0.0268 | +0.0078 | -0.0056 | +0.0642 |
| 24 | +0.0144 | -0.0105 | -0.0137 | +0.0119 |
| 28 | +0.0068 | -0.0061 | -0.0081 | +0.0028 |

Changing candidate policy has not revealed a large late-layer group benefit.
Small late effects still require precision/context controls; zero no-op error
does not establish their numerical accuracy. Text states retain earlier image
evidence, so these are conditional residual visual-token effects.

## Event counts and candidate geometry

The unchanged original event (all |singleton gains| <1 pp, joint gain >5 pp,
excess >2 pp) occurs **zero times for all criteria and depths**. The stricter
all-proper-subsets-negligible event is also absent. Zero observations do not
prove zero population prevalence.

Without requiring negligible singletons, groups with joint gain >5 pp and excess
>2 pp at boundary 0 number: uniform **8/400 (7 images)**, local **2/400 (2 images)**,
similar **8/400 (7 images)**, diverse **5/400 (4 images)**. At boundary 8: uniform
2/400 and diverse 2/400, each on two images; none for other criteria. At 16/24/28
all counts are zero. These filters are descriptive, not hypothesis tests.

| Criterion | Mean within-group cosine | Mean Manhattan patch distance |
|---|---:|---:|
| Uniform | 0.357 | 16.22 |
| Local | 0.541 | 1.33 |
| Similar | 0.896 | 9.46 |
| Diverse | 0.011 | 15.72 |

The selector changes representation similarity as intended. Similar groups are
also spatially closer than uniform; that association prevents attributing their
effects exclusively to representation similarity. Diverse and uniform have
similar mean spatial spread, but this is not a matched-geometry causal control.
Candidates are selected from pre-decoder embeddings and are not question-conditioned.

## Statistical limits and decision

5,000 paired image-cluster bootstrap resamples, seed 2026111602. Intervals are
pointwise, exploratory and uncorrected for multiple comparisons. Resampling
conditions on these two candidate repeats and does not cover numerical error or
the validity of tiny-set interventions. The images were already used in exploration;
this is not held-out confirmation. H4 magnitude is not beneficial joint utility.

The result strengthens the case for investigating **selection utility separately
from functional interaction**. A positive early selection advantage is present,
but the hypothesis of individually negligible tokens rescued by grouping remains
unsupported here. Prioritise matched background contexts and precision controls
before larger groups or a claimed group-preserving pruning method. A future pruning
evaluation must measure full answers, realistic token budgets and selection cost.

## Timing, memory and evidence

Measured suffix inference: **1,608.46 s (26m48s)**; median condition **13.14 ms**.
Maximum reported inference allocation: **13.55 GiB**, excluding model-selection
stage and not equivalent to driver memory. Scorer model load: **3.15 s**;
separate selector load **3.66 s**, summed candidate extraction/selection **25.30 s**.
GPU guard, startup, checks, file output and CPU audits account for remaining walltime.
Warm-up is excluded from recorded condition latency.

At the same number of candidates/depths, 1,000 questions would imply roughly
**2.2 h suffix inference / 2.5 h total** by linear extrapolation, not a measured
large-run benchmark. Different overlap, prompt lengths and I/O can change this.

Raw results remain at:
`artifacts/representation-groups-explore-530920.hpc3-head1.unitn.it/`.
Compact evidence saved here: `selected_manifest.json`, `run_config.json`,
`audit.json`, `analysis.json`. The latter contains all means, paired intervals,
event counts, tail diagnostics, log metrics and raw input hashes.

```bash
module load Python/3.11.3-GCCcore-12.3.0
python3 experiments/group_interactions/verify.py \
  artifacts/representation-groups-explore-530920.hpc3-head1.unitn.it/results \
  --manifest experiments/representation_groups/selected_manifest.json
OPENBLAS_NUM_THREADS=1 artifacts/analysis-env/bin/python \
  experiments/representation_groups/analyze.py \
  artifacts/representation-groups-explore-530920.hpc3-head1.unitn.it \
  --output experiments/representation_groups/analysis.json
```
