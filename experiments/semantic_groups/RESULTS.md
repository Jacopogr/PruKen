# Semantic candidate results — verified 2026-11-16

**Completed successfully.** Job `533941.hpc3-head1.unitn.it`, PBS exit 0,
44m14s on one H100 NVL under exclusive node placement, `hpc3-g05-n01`.
Start 12:15:50 CET, completion registered 13:00:05 on November 16.
No further GPU job, commit or push was performed.

## Verification

All **181,200 unique conditions**, **12,890 quartet/depth observations** and
1,000 full-retention checks are present. Observed full-retention logit/probability
discrepancy is exactly zero. Candidate audit passed for all 200 questions;
the independent output audit was repeated and passed. Probe `533584` also passed
(1m16s, 1,008 conditions, 70 group/depth records, uncached/cached checks).
Environment/model revisions and official OCR prompts match the preceding run.

The original first-target-token probability measurement and thresholds are kept.
Candidates are selected before interventions, without target answers or utility
scores. The result below must be interpreted with the tokenization caveat.

## Early utility: full 200-question comparison

Equal-image weighting over 199 images; average repeats/questions within image.
All values below are **probability points**, not generated-answer accuracy.

| Criterion, boundary 0 | Joint gain over empty visual set | Additive excess |
|---|---:|---:|
| Uniform | +1.375 | +0.037 |
| Local | +1.290 | -1.355 |
| Similar | +1.563 | -0.589 |
| Diverse | +4.294 | -1.378 |
| Question top | **+5.785** | **-4.711** |
| Question diverse | **+5.054** | **-2.042** |

Question-top minus uniform gain is +4.410 pp, paired exploratory 95% interval
[+2.531, +6.596] pp; question-diverse minus uniform is +3.679 pp,
[+2.040, +5.644] pp. This shows a utility advantage under the measured response,
not average superadditivity. Question-top excess is -4.711 pp,
[-7.467, -2.310] pp; question-diverse excess -2.042 pp, [-3.397, -0.897] pp.

## Same-word comparison on the identical eligible subset

Only 89 questions (89 images) admit two distinct same-word quartets according
to the predefined geometry rule. Restrict every criterion to these images.

| Criterion, boundary 0 | Joint gain | Additive excess |
|---|---:|---:|
| Uniform | +1.535 | -0.026 |
| Local | +1.436 | -1.369 |
| Similar | +1.436 | -0.505 |
| Diverse | +4.993 | -0.933 |
| Question top | +6.269 | -4.546 |
| Question diverse | +5.045 | -1.890 |
| Same word | **+1.642** | **-0.054** |

Same-word minus uniform joint gain is +0.107 pp, interval [-1.096, +1.436] pp.
No clear average advantage is established; this does not establish equivalence
or absence of word-level joint coding. Coverage, detector boxes and selecting
only four patches constrain this test.

## Depth profiles for the new criteria

| Boundary | Question top (200 questions) | Question diverse (200) | Same word (89) |
|---|---:|---:|---:|
| 0 | +5.7852 | +5.0537 | +1.6418 |
| 8 | -0.0389 | -0.0022 | -0.0585 |
| 16 | -0.0040 | +0.0124 | +0.0076 |
| 24 | -0.0045 | -0.0073 | -0.0054 |
| 28 | +0.0000 | -0.0038 | -0.0011 |

No large late-layer mean benefit emerges under these policies. Small signed
effects require caution about FP16, response scale and preserved text states.
The same-word column has a different image population; use the matched numeric
export for cross-criterion comparisons at each depth.

## Two flagged quartets, one image

The unchanged low-singleton/high-joint event occurs **2/400 times for question_top
at boundary 0, both on question 38048 / image 803e0332090b144f**. This is **one
image out of 199**, not two independent confirmations. One is ranks 1–4; the
other ranks 5–8. No such event occurs for any other policy or boundary.
The stricter event requiring negligible effects for every proper subset occurs
zero times throughout the experiment.

Question: “What pages are they reading?” Reference: `88 89`.

| Rank band | Maximum absolute singleton gain | Joint gain | Excess | H4 | Maximum proper-subset gain magnitude |
|---|---:|---:|---:|---:|---:|
| 1–4 | 0.051 pp | +5.169 pp | +5.337 pp | +1.472 pp | 2.429 pp |
| 5–8 | 0.122 pp | +9.932 pp | +9.846 pp | +3.029 pp | 3.451 pp |

These are functional nonadditive effects under the fixed probability metric.
They are not evidence that all four tokens are necessary: some proper subsets
have appreciable effects, and neither passes the stricter event. The H4 terms
change sign in log-probability (-1.017 and -0.913 nats), illustrating response-
scale dependence. This is an exploratory case on already explored images.

### Tokenization caveat: what the event actually scores

The encoded target `88 89` is `[29871, 29947, 29947, 29871, 29947, 29929]`.
The first piece **29871 is the standalone SentencePiece boundary `▁`**, which
decodes to an empty string by itself. Thus these two events measure a change
in the probability of emitting a boundary piece, **not either page-number digit**.
The reference rule in the imported official `llava/eval/llava_tokenizer.py`
(lines 98–99) also uses `tokenizer.encode(..., add_special_tokens=False)[0]`.
This is a limitation of the retained operational measurement, not a silently
changed target rule. No conclusion about reconstructing `88 89` is justified.

A CPU SentencePiece audit of all 200 frozen references finds **41/200** begin
with this standalone piece. Event token IDs were additionally checked in the
actual raw inference conditions. Preserve the paper-style primary measure;
any future content-token or full-answer validation must be a separately labelled
analysis with explicit conditioning, not a replacement of these recorded results.

### Padding caveat

Each flagged quartet contains **three patches entirely in square padding** and
one patch overlapping the original image. Original image dimensions 1024x768;
vertical padding is 128 pixels on each side before square resizing. The two
quartets are `[444,557,559,569]` and `[289,542,574,575]`.

Across all images, the question-top policy selects about **50.4%** patch centers
in padding, versus **24.5%** for uniform and **26.9%** for question-diverse.
These are equal-image-weighted fractions of selected centers. This is evidence
that attention-based selection is not straightforward localization of relevant
image content. However, CLIP patch representations are contextual: padding-region
tokens can carry information from the image, so geometric padding is not proof
that their hidden states are uninformative. No attention-sink mechanism is proven.

## Interpretation and statistical limits

These policies increase early first-token utility, but the sample does not
support broad positive mean superadditivity. The new threshold events are confined
to one image and a boundary-token target. They should be reported as a diagnostic
case and measurement limitation, not a robust semantic joint-coding discovery.
Same-word grouping yields no clear gain over matched random groups here.

5,000 paired image-cluster bootstrap replicates, seed 2026111604; pointwise,
exploratory 95% percentile intervals without multiplicity correction. They
condition on candidates and do not cover numerical error. Images have already
been explored; no held-out confirmation. Record counts are not independent
observations. Selection from block 2 also evaluated at boundary 0 is diagnostic,
not a deployable pre-decoder pruning algorithm. No OCR, contexts, targets,
thresholds or candidate IDs were changed after seeing results.

## Timing and evidence

Measured suffix inference **2,487.37 s (41m27s)**, maximum recorded inference
allocation **13.69 GiB**, scorer model load **2.67 s**. Question-candidate
selection load **2.71 s**, summed extraction/selection **12.44 s**; inherited
old selection timing is not a new cost. The remainder of 44m14s includes
startup, full checks, warm-up, I/O and audits. Warm-up is excluded from suffix
condition timings. Allocation is not total driver memory.

At unchanged policy/coverage/depths, linear extrapolation to 1,000 questions
would imply roughly **3.5 h suffix inference / 3.7 h total**, subject to word
eligibility, prompt lengths, overlap and I/O. This is not a measured larger run.

Compact evidence: `analysis.json` (both populations, paired intervals, rank-band
diagnostics, cases and geometry), `event_conditions.json` (all 32 relevant raw
conditions), `tokenization_audit.json`, `selected_groups.json`, config/audits and
SHA256SUMS. Full raw run remains Git-ignored at
`artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it/`.

```bash
module load Python/3.11.3-GCCcore-12.3.0
python3 experiments/group_interactions/verify.py \
  artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it/results \
  --manifest artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it/manifest.json
OPENBLAS_NUM_THREADS=1 artifacts/analysis-env/bin/python experiments/semantic_groups/analyze.py \
  artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it --output experiments/semantic_groups
.venv/bin/python experiments/semantic_groups/audit_targets.py \
  artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it/manifest.json \
  --output experiments/semantic_groups/tokenization_audit.json
```
