# Frozen confirmation protocol

Version 1; frozen before viewing any outcome on the new sample. This extends
the 40-image calibration, not the paper's exact sequence experiment. Primary
purpose: compare answer-utility measurements under unchanged official OCR prompts
and retain-only visual interventions. This is not a deployable pruning algorithm.

## Population and selection

Exclude every image in the previous TextVQA-20 and TextVQA-200 manifests; all
subsequent explorations used those images. Among remaining validation images,
choose the lowest native question ID per image. Exclude images where that
question's canonical normalized reference is empty (there is no first target
token); record all such exclusions before sampling. This data-only eligibility
rule was added during preparation when the empty-reference assertion triggered,
before any new-image inference or sample manifest was frozen. Uniformly sample 500 distinct
images with Python RNG seed 2026111702, keeping random order. The first 200 form
a nested uniform fallback sample, chosen only by scheduler/runtime availability,
never by outcomes. Do not balance target strata or remove difficult examples.
Five previously explored images are used solely for the technical probe.
Freeze all IDs, image hashes, OCR prompts, annotations and variants on disk.

Candidates: two uniform, two cosine-diverse, two question-top quartets. Reuse
the established deterministic selectors unchanged (their existing seeds and
question-ID rules). Select from unpruned representations before computing any
intervention outcome. Question-top uses layer-2 question-query attention;
its use at boundary 0 is diagnostic and has a selection cost. Freeze the same
six quartet IDs across boundaries 0, 8, 16, 24, 28. Original RoPE positions,
text states, shallow caches, FP16/no quantization, checkpoint revisions and
greedy generation (128 tokens/EOS) remain unchanged. Full model and empty
retained-visual controls are included. Deep empty conditions are not image-free.

## Fixed measurements and scope

1. Original first canonical reference-token probability, including token 29871
   when present. Canonical reference remains the most frequent official-normalized
   annotation with lexical tie-break. Preserve original no-EOS sequence metrics.
2. Finite-set answer likelihood: collect all stripped original annotations, their
   official-normalized forms, and each normalized form with its first character
   uppercased. No variants inferred from model predictions. Tokenize without BOS,
   append EOS, deduplicate identical token-ID sequences, retain aliases. Verify
   all variants have positive official TextVQA credit. EOS makes prefix-related
   strings disjoint completed token events. These are a finite set of spellings,
   not the complete semantic/evaluation equivalence class or all tokenizations.
   Report logsumexp of full sequence log probabilities, and logsumexp weighted
   by each variant's official soft TextVQA score. Do not length-normalize this
   probability sum. Also export each variant's log probabilities and weight.
3. Greedy generated answer scored with the original official evaluator against
   all ten annotations. Keep per-condition answer strings and token IDs.

Original metrics and generation cover all 16 subsets of every quartet (deduplicated).
The new variant likelihoods cover **empty/full plus all six complete quartets**.
This scope directly supports the measurement-ranking comparison without multiplying
the expensive variant passes over every singleton/triple. Do not claim variant-based
high-order interactions from these incomplete variant coalitions.

## Primary estimand, fixed before outcomes

At boundary 0, within each image choose one of the six quartets by maximizing
(A) original first-token probability or (B) finite-set score-weighted log mass.
Use exact metric values; ties use fixed order uniform, diverse, question_top,
then repeat 0 before 1. Compute the **paired difference in actual generated
TextVQA score, B minus A**, averaged equally over images. Report a two-sided
95% percentile image bootstrap interval (10,000 draws, seed 2026111703).
This is the single primary contrast. A positive interval excludes zero in favor
of improved diagnostic ranking; an interval spanning zero is inconclusive,
not equivalence. These reference-aware selectors are diagnostic oracles and
cannot be deployed without ground truth. The original metric is not asserted
to have been designed for this exact oracle task by the authors.

Secondary exploratory contrasts: canonical mean log likelihood, unweighted
variant log mass, boundaries 8/16/24/28, per-policy gains, marker/nonmarker strata,
within-image rank disagreements and actual score ties. Report their multiplicity;
no confirmatory claims based on choosing the best secondary result. Preserve
continuous effects; do not recycle probability-point thresholds for log mass.
Report sample composition, variant counts/lengths, full/empty scores, truncation,
free-prefix coverage and zero-score ties. No outcome-based exclusions, sample
size changes or early stopping. Partial runs must be labelled incomplete.

## Verification and scheduling

Reuse the validated engine and check the new EOS-terminated variant pass against
independent ordinary-model pruning hooks on the old-image probe. Run matched
FP16 eager / FP32 eager controls on the first two probe images at 0/24; keep
all numerical differences visible. FP32 casts loaded weights and does not restore
weight information lost in the stored checkpoint. Main run repeats full-retention
checks and validates input hashes, token counts, scoring and variant arithmetic.
Probe checks/timing are completed before submitting main inference. Timers separate
loading, teacher forcing, autoregressive generation and variant passes; checks in
probe variant timing make that projection conservative. No login-node GPU work.

Try a 500-image allocation in commonGPUQ only after a measured runtime budget is
ready. If it remains queued over a short scheduling observation (approximately
60 seconds), cancel that pending job and submit the fixed 200-image fallback to
shortGPUQ. Do not leave both jobs queued/running. A long request cannot use H100
nodes assigned only to shortGPUQ (maximum 7h59). Record actual state/start time;
submission time is not execution time. Account for increased variant cost: the
previous 9.76-hour estimate covered the old protocol only. No automatic extension
to 500 after viewing results. Checkpoint progress and audit only completed runs.

## Interpretation

Finite-set variants address some formatting and answer-alias mismatch but leave
unlisted valid answers and alternative token paths uncovered. Variant counts and
reference lengths vary across images; the primary comparison is within-image.
Greedy score is discrete and likelihood changes can fail to change decoded text.
The intervention retains only four visual tokens and may be out of distribution.
No claim of Shannon/PID synergy or refutation of the information horizon follows
from the sign of an interaction or a successful diagnostic ranking contrast.
