# Validity of first-target-token measurements

Calibration experiment following [the project review](../../PROJECT_REVIEW_2026-11-16.md).
The 40-image calibration and separate known case completed successfully in job
536201. See [RESULTS.md](RESULTS.md) for the verified findings, limitations,
numerical sensitivity and reproducible CPU analysis.
Preserve the official OCR prompt, original target rule, retain-only intervention,
four-token groups, LLaVA-1.5-7B/CLIP revisions, FP16 without quantization, and
depths **0, 8, 16, 24, 28**. Add explicitly defined sequence/generation diagnostics.
See [UPSTREAM_METRIC_AUDIT.md](UPSTREAM_METRIC_AUDIT.md) for what is and is not
verified about the paper's Appendix 12.

## Frozen calibration sample

From the existing 200 questions: retain lowest qid per image, exclude known case
38048, classify targets by initial standalone SentencePiece boundary 29871,
then sample 20 per stratum with Python Random seed 2026111605. Interleave strata
so the first five technical-probe examples contain both types. No utility,
interaction effect, model correctness or answer-region outcome enters sampling.
This deliberately balanced sample is not representative of the natural stratum
frequency and is not held-out confirmation. Numeric targets differ from other
targets in content/length as well as tokenization; stratum differences alone
are not causal tokenizer effects.

Keep two existing quartets each from uniform, diverse and question_top policies.
Same IDs across metrics and depths; all 16 subsets, full/empty controls, shared
conditions evaluated once. Known question 38048 (`88 89`) is a **separate
diagnostic** with its two original question_top quartets, excluded from aggregate
calibration estimates. Main total: **17,770 unique conditions**, 40 calibration
images + 1 separate case, five depths. Targets and all ten annotations are saved.

## Metrics

Every condition records primary first-token probability, every reference-token
conditional log probability, joint/mean reference log likelihood, teacher-forced
mean probability, secondary mean excluding piece 29871, generated-prefix reference
probabilities with coverage, generated token IDs/text, official TextVQA score,
EOS/cap status, numerical check errors, timings and allocator peak.

EOS is not included in reference likelihood; length-normalized and unnormalized
results are distinct. The teacher-forced reference is computed causally with the
intervention active, not from an unpruned answer cache. Actual generation uses
per-layer DynamicCache: full prefix caches before the boundary, pruned visual
caches from it onward; subsequent decode positions preserve the original prompt
position convention. No reference-answer token is provided to greedy generation.
Reference probabilities are measured along its actual generated prefix separately.

Partial generated-prefix coverage is explicitly flagged; comparisons requiring
the whole reference must restrict/stratify by coverage rather than silently
compare variable prefix lengths. This diagnostic is not labelled a precise
reproduction of Appendix 12 because its implementation/conditioning was not found.

## Technical probe and precision controls

Five examples, one quartet per policy, boundaries 0/24. Verify:

- Full-retention teacher logits against the ordinary model forward.
- Every subset size 0–4 against independent end-to-end pruning hooks.
- Cached teacher-prefix predictions against parallel teacher forcing for up to
  three positions; causal masks and original positions apply in both.
- Cached greedy predictions against independent uncached greedy forwards for
  empty/quartet sets over three decode steps, requiring identical argmax tokens.
- Primary prefill probability versus the first teacher-forced probability in
  every generated condition; discrepancy saved as numerical sensitivity. Primary
  uses canonical prompt-prefill logits, not the parallel teacher first position.
- CPU completeness, token/sequence arithmetic, target/prompt consistency, official
  per-condition TextVQA score and coverage recomputation.

The initial technical attempt `535821` stopped at a cached-vs-parallel FP16
teacher probability discrepancy 0.0036915 (max logit 0.015625), exceeding the
previous 0.002 probability bound. It generated no completed calibration results.
The retry records such FP16 differences as numerical sensitivity warnings while
retaining the 0.0625 logit bound; other FP16 structural reference checks retain
the probability bound. **FP32** cached-vs-parallel checks require both max logit
0.001 and max target probability 0.00002. These diagnostic rules were revised
during technical calibration, not after examining semantic effects. Old failed
logs/source copies are preserved. Warnings must remain visible in reports.

Within the same probe allocation, first run two teacher-forcing-only controls
on the first two examples, one question_top quartet and every subset at 0/24:
**FP16 eager** and **FP32 eager**. Compare those to separate precision arithmetic
from backend differences; matched FP16 FlashAttention rows provide the backend
contrast. FP32 uses float-cast loaded weights/vision encoder and explicit causal
attention, not FlashAttention. These are local numerical diagnostics, not a
universal precision bound. Generation is not repeated in the precision controls.
They also compare cached teacher steps to independent/parallel references before
starting the main five-example FP16 generation probe.

## Execution

```bash
module load Python/3.11.3-GCCcore-12.3.0
python3 experiments/measurement_validity/test_protocol.py
.venv/bin/python experiments/measurement_validity/prepare.py
qsub experiments/measurement_validity/probe.pbs
# After auditing the probe AND checking its runtime/precision report:
qsub -v MEASUREMENT_PROBE_RUN=artifacts/measurement-validity-probe-PROBE_JOB_ID experiments/measurement_validity/calibration.pbs
```

No new packages/assets or upstream edits. Uses the existing environment and
exclusive-node H100 guard; node reservation may exclude a second physical GPU.
Probe limit 1h; calibration request **2h**, reduced after the completed probe
535843 measured 0.16914 s/condition (17,770-condition linear projection ~50min).
Readiness check requires audited probe/precision outputs, identical manifest and
2x projected workload plus 10min startup below a 115min budget. The request is
a ceiling, not a guarantee; likelihood and autoregressive generation costs differ
from the earlier first-token-only runs.
Full generation cap and long OCR prompts can produce substantial variability.

Output directories:
`artifacts/measurement-validity-{probe,calibration}-JOBID/`.
Source/environment/manifest/GPU evidence is saved. The probe must pass primary
and precision audits before main work. Warm-up and validation are excluded from
recorded teacher/generation timing; model loading reported separately. Generation
timing includes decode, CPU text decoding and official score computation; it is
not a pure CUDA-only latency benchmark. Allocated memory includes resident weights.

## Analysis locked before results

Analyse the two strata separately, with paired comparisons across metrics,
criteria and depth. Exclude the known case from calibration inference. Primary
questions: do first-token gains predict reference-content and actual-answer
benefits, and do candidate rankings/depth profiles change? Report disagreement,
generation truncation/coverage, reference length and all examples, not only extremes.
Use image-level paired uncertainty with appropriate caution about multiple
exploratory comparisons. Do not transfer probability-point event thresholds
unchanged onto log likelihood or change the old first-token definition.

This is calibration on explored images. A surviving hypothesis must be frozen
and confirmed on new image-disjoint data before broad claims about the paper.
Do not equate a first-token boundary piece with uselessness without checking
whether it predicts content/answer benefits. No new pruning algorithm is claimed.
