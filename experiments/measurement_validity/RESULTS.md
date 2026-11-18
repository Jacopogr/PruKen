# Measurement-validity calibration — 16 November 2026

Job **536201.hpc3-head1.unitn.it** completed with PBS exit status 0 on
`hpc3-g05-n01`, one NVIDIA H100 NVL, in **48m47s** (17:18:28–18:07:16 CET).
The allocation was exclusive. LLaVA-1.5-7B, FP16, no quantization, official OCR
prompts, PyTorch 2.1.2/CUDA 12.1, Transformers 4.37.2, FlashAttention 2.5.9.post1.
Exact model revisions and configuration are in
[calibration_results/config.json](calibration_results/config.json).

All **17,770 conditions** and **205 image/depth units** passed the completeness,
frozen-input, arithmetic and official TextVQA scoring audit, independently rerun
after completion. No generation hit the 128-token cap (maximum observed: 17,
including EOS). Full-retention metrics and generated token sequences are identical
across all five intervention boundaries for each image. This does not establish
that all pruned conditions are numerically insensitive.

## What was measured

There are **40 calibration images**, with 20 starting their frozen reference with
the standalone SentencePiece boundary token 29871 and 20 starting with another
token. These are previously explored images, not a held-out sample. The known
case 38048 is an additional diagnostic, excluded from aggregate estimates.

Each calibration image has two quartets per selection criterion: uniform,
representation-diverse, and question-attention top-ranked. Every subset of each
quartet is measured at boundaries 0, 8, 16, 24 and 28, sharing repeated conditions.
The 1,200 calibration group/depth records are not 1,200 independent observations.

Below, a **gain** means retaining the quartet minus retaining no visual tokens
from the intervention boundary onward. Text states and shallower-layer caches
are preserved. In deeper interventions, the empty condition can still contain
visual information in text states and earlier caches. OCR remains available.
This is a severe retain-only diagnostic, not a practical pruning comparison.

Probability and score differences are in percentage points (pp). Mean sequence
log likelihood is in nats per reference token, excluding EOS. Higher is better.
Each image receives equal weight, averaging its two groups per criterion first.
Intervals are 5,000-replicate paired image bootstrap 95% intervals, **pointwise
and exploratory**, without correction for the many comparisons. Twenty images
per stratum cannot establish equivalence, absence of effects, or rare-event rates.

## Early-layer findings

Boundary 0, 20 images whose reference starts with token 29871:

| Selection | First-token gain (pp) | Mean reference log-likelihood gain | Mean gain excluding boundary tokens | Generated TextVQA score gain (pp) |
|---|---:|---:|---:|---:|
| Uniform | +4.831 | +0.0526 | +0.0190 | −4.25 |
| Diverse | +19.969 | +0.0720 | −0.0547 | +2.50 |
| Question top | +28.457 | +0.1438 | −0.0468 | 0.00 |

For question-top, the first-token gain interval is **[+15.30, +43.18] pp**;
the TextVQA gain interval is **[−20, +20] pp**. The reference mean-log gain
interval is [+0.0144, +0.2720], while excluding boundary tokens gives
[−0.1810, +0.0346]. Thus a large, consistently positive first-token signal does
not automatically transfer to content-token likelihood or actual answer benefit.
The zero mean score gain hides individual improvements and deteriorations.
Excluding boundary tokens still conditions on them in the reference prefix: it
is a sensitivity diagnostic, not marginalization over answer formatting.

Question-top minus uniform gives +23.626 pp on the first token
([+11.263, +37.220]), but only +4.25 pp in TextVQA score ([−11.5, +20.0]).
These data do not establish an accuracy advantage of question-top over uniform.

Among the **34/40 question-top groups** with first-token gain >1 pp, spanning
17 images, 4 improve TextVQA score, 28 leave it unchanged and 2 worsen it.
Twenty of those 34 have nonpositive mean log-likelihood gain after excluding
boundary tokens. These are dependent, descriptive counts; unchanged score can
also reflect the discreteness of greedy decoding and evaluation.

Boundary 0, the 20 images with another initial reference token:

| Selection | First-token gain (pp) | Mean reference log-likelihood gain | Generated TextVQA score gain (pp) |
|---|---:|---:|---:|
| Uniform | −0.0056 | −0.0511 | +10.50 |
| Diverse | −0.0091 | −0.1688 | +10.75 |
| Question top | −0.0100 | −0.4278 | +12.50 |

Here the frozen first-token probabilities are tiny, even for the full model:
mean **0.03772%**, while its official TextVQA score is **53%**. The strata differ
in answer type and length as well as tokenization, so comparing them does not
isolate a causal tokenizer effect. Their deliberately balanced mixture is not
a population estimate for TextVQA.

### Exact reference spelling is a second measurement limitation

For **9 of these 20 images**, the full-model answer differs from the frozen
reference only by capitalization and obtains full TextVQA credit. Examples:
`no` → `No`, `texas` → `Texas`, `process` → `Process`, `yes` → `Yes`.
Their first token IDs differ. Nine of the ten fully correct answers in this
stratum have this case-only mismatch. Another correct answer matches a different
accepted annotation rather than the selected canonical reference.

The reference was normalized during our target preparation. Official evaluation
accepts formatting variants and multiple answers, while exact-token probability
targets one spelling. **Sequence likelihood alone does not remove this mismatch.**
This is established for our frozen targets, not a measured claim about the exact
frequency in the authors' experiments or their reference-selection pipeline.

### Candidate rankings depend on the metric

For the marker stratum at boundary 0, comparing all 15 candidate pairs within
each image yields 300 dependent comparisons:

- First-token versus mean sequence log-likelihood: 201 concordant, 99 discordant.
- First-token versus mean nonboundary log-likelihood: 127 concordant, 173 discordant.
- First-token versus teacher-forced mean probability: 240 concordant, 60 discordant.
- First-token versus TextVQA score: 30 concordant, 10 discordant, **260 tied**.

For the other-token stratum, sequence-log rankings agree much more often
(271/300); TextVQA again has many ties (267/300). These observations do **not**
support the blanket claim that the first-token signal is uncorrelated with utility.
The arithmetic average of token probabilities can behave differently from log
likelihood; neither is interchangeable with generated-answer accuracy.

## The previously flagged case

Question 38048, “What pages are they reading?”, frozen reference `88 89`.
Its first reference token is the standalone boundary piece, not the digit 8.
All values below are from the new run at boundary 0.

| Visual set | First-token probability (%) | Mean reference log likelihood | Generated answer | TextVQA score |
|---|---:|---:|---|---:|
| Empty | 0.2100 | −4.0306 | Reading | 0 |
| Question-top ranks 1–4 | 5.3786 | −3.0754 | Problems | 0 |
| Question-top ranks 5–8 | 10.1422 | −2.8149 | Reference | 0 |
| Full 576 tokens | 75.2343 | −2.0833 | 109 | 0 |

The two quartets still satisfy the original first-probability event criterion.
They also improve sequence log likelihood and nonboundary conditional likelihood,
so the observation is **not solely a boundary-token effect**. Nevertheless, neither
produces the correct answer, and the full model is also wrong. This is a useful
diagnostic of the gap between likelihood changes and decoding, not evidence of
practical answer recovery or a general joint-coding phenomenon. The previous
padding/context limitations still apply. No additional calibration quartet meets
the original first-token event criterion at any tested depth.

The case's four-way inclusion–exclusion effects also change sign across scales:
first-token probability gives +1.472 and +3.029 pp, whereas mean reference log
likelihood gives −0.1480 and −0.0932 nats/token. Excess over singleton gains remains
positive for the reference log likelihood (+0.5618 and +0.5859 nats/token).
Excess over singletons and the pure four-way term therefore answer different
questions; neither sign alone establishes information-theoretic shared coding.

## Depth, numerical precision and coverage

The large early first-token gains generally diminish at later boundaries. For
question-top in the marker stratum, first-token gain goes from +28.457 pp at 0
to −0.0073 at 8, +0.1011 at 16, +0.0137 at 24 and +0.0362 at 28. Other metrics
show small residual effects, with occasional changes in discrete answers. These
data neither demonstrate literal zero information at depth nor contradict the
paper's broad horizon result. The paper already includes a sequence diagnostic;
see [the source audit](UPSTREAM_METRIC_AUDIT.md) before describing novelty.

Main-run full-retention structural checks passed with no warnings. Across all
conditions, however, canonical prefill versus parallel teacher-forcing first
probabilities differ by up to **0.41366 pp** in the marker stratum (0.00339 pp in
the other stratum). The separate probe's matched FP32-eager versus FP16-eager
differences reached **1.1497 pp** on 68 conditions from two images. These are
different comparisons and neither is a universal numerical error bound. Main-run
checks only repeat the full-retention reference; the stronger pruned/cache checks
were conducted in the probe. Small late-layer effects and cancellation-based
interaction estimates need targeted precision confirmation before interpretation.

Generated-prefix reference coverage is incomplete in **1,295/8,795** marker
conditions and **2,390/8,815** other-token conditions because generation ends
before the entire reference is covered. This is not hitting the generation cap.
The JSON reports secondary free-prefix comparisons only when both matched
conditions cover the whole reference, with eligible counts. That selection depends
on the outcome and cannot replace the fixed-sample primary analysis. It is not
claimed to reproduce Appendix 12 exactly.

## Assessment and next experiment

The most defensible direction now is **validating visual-token utility measures
against answer content and actual task performance**, retaining joint coding as
the motivating question. This calibration supplies concrete metric disagreements
and a reference-formatting confound, but does not refute the paper or establish a
better pruning algorithm. Another large search for rare first-token events alone
would have a weak evidential return.

Before scaling, freeze a target/metric comparison with:

1. The existing first-token measure unchanged for continuity.
2. Sequence likelihood for explicitly defined answer variants, including original
   annotation spellings and case variants selected without looking at model
   outputs. Treat their aggregate as a defined finite-set proxy, not the exact
   probability of the complete TextVQA equivalence class. Deduplicate variants;
   account for lengths/EOS and avoid double-counting prefix-overlapping strings.
3. Actual greedy generation scored with the official evaluator as the practical
   endpoint; retain the original reference likelihood as a diagnostic.
4. Prespecified paired image-level comparisons of candidate rankings/utility,
   and FP32 checks on a small, outcome-blind subset plus separately labelled
   interesting cases. Keep OCR and intervention conditions fixed.

Then use **new image-disjoint data**, with a natural-frequency sample plus an
explicitly labelled stratified diagnostic if needed. Around 200–500 images is a
reasonable budget range, not a power guarantee; determine the final number from
the primary paired endpoint and the smallest effect worth detecting. Keep the
known case and these 40 explored images out of confirmation. Avoid interpreting
a change in formatting or a log-scale interaction as information-theoretic synergy.

## Runtime, evidence and reproduction

- Model loading: **3.074s**, with existing local caches.
- Teacher-forced likelihood passes: **540.686s** (9m01s).
- Generation, decoding and official per-answer scoring: **2,296.904s** (38m17s).
- Measured condition work: **2,837.589s** (47m18s), excluding warm-up/checks.
- Peak allocated GPU memory, including weights: **13.907 GiB**.
- Calibration cost: **70.253s/image** for six quartets and five boundaries.

At the same protocol and observed lengths, 200 images project to **3.90h** and
500 to **9.76h** of measured condition work on one H100, plus setup/check overhead
and queue time. Extra reference variants or longer answers increase the cost.
Split a 500-image run into several audited jobs: one job would exceed the observed
shortGPUQ limit. Exclusive placement can reserve the whole node despite using
one GPU, so these are elapsed execution estimates, not billing estimates.

Raw outputs remain under the ignored directory
`artifacts/measurement-validity-calibration-536201.hpc3-head1.unitn.it/`.
Compact evidence, all 1,210 group/depth effects (including the known case), selected
answers, hashes, intervals and plots are in [calibration_results/](calibration_results/).
The known case is excluded from all calibration summaries.

```bash
qstat -fx 536201
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
.venv/bin/python experiments/measurement_validity/verify.py \
  artifacts/measurement-validity-calibration-536201.hpc3-head1.unitn.it/results
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 artifacts/analysis-env/bin/python \
  experiments/measurement_validity/analyze.py \
  artifacts/measurement-validity-calibration-536201.hpc3-head1.unitn.it \
  --output experiments/measurement_validity/calibration_results
```

No additional GPU job was submitted for this analysis. No commit or push.
