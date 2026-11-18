# Joint visual contributions with answer-set measurements

Version 1, frozen 17 November 2026 before new coalition-variant outcomes.
This is a small **calibration on explored images**, not held-out confirmation.
The original research question motivates a retain-only intervention study of
functional nonadditivity, not an estimator of Shannon/PID shared information.

## Cohort, candidates and controls

From the completed 200-image confirmation manifest, sort native question IDs and
sample 20 with `random.Random(2026111706).sample(ids,20)`. Use IDs only, without
filtering on first-token flags, score gains, correctness or numerical margins.
Reuse all six fixed quartets (two uniform, two diverse, two question-top) and
their exact patch IDs at boundaries **0, 8, 16, 24, 28**. Keep the official OCR
prompts, all text states, original RoPE positions, pinned LLaVA/CLIP revisions,
FP16/no quantization and deterministic generation (EOS or 128 tokens).
Select no new candidates from response outcomes. Empty/full controls are shared;
all 16 subsets per quartet are evaluated, with repeated coalitions deduplicated.

On every coalition, measure original first-token probability, original canonical
sequence diagnostics, every already frozen annotation-derived variant including
EOS, weighted/unweighted finite-set mass, actual generated answer and official
TextVQA soft score. This fills the missing singleton/pair/triple **variant**
measurements; the earlier primary +5.85 pp analysis remains unchanged.

Outcome-blind numerical subset: choose two initial-boundary and two other-target
images from those 20 using RNG seed 2026111707, based only on reference token IDs.
Evaluate every coalition of the same six groups at boundaries 0/24 under
FP16 eager and FP32 eager, alongside the main FP16 FlashAttention results.
If a stratum has fewer than two, include it fully and fill remaining slots by ID
sampling without outcomes. Report subset membership and avoid universal bounds.
FP32 casts loaded weights/vision encoder; no new checkpoint precision is inferred.

## Fixed estimands

For each group G, let f(S) be a scalar response to retaining subset S of its visual
tokens from the intervention boundary onward. Export:

- Singleton gains I_i = f({i}) - f(empty).
- Joint gain D = f(G) - f(empty).
- Excess over singleton prediction E = D - sum_i I_i.
- Four-way term H4 = sum_{S subset G} (-1)^(4-|S|) f(S).
- Maximum singleton/proper-subset gains and all subset-size distributions.

Main response scale is **score-weighted finite-set probability mass**, computed
as exp(saved logsumexp). Report raw continuous effects, signed and absolute, by
depth/policy, with equal image weights (average groups within image first).
Also compute the same functional contrasts for unweighted variant mass,
canonical-plus-initial-uppercase EOS probability mass, first-token probability,
and their log counterparts where defined. Interactions are scale-dependent;
probability/log signs must never be conflated, nor E and H4.

All response scales are measured from the same intervention. EOS-terminated
token paths are deduplicated. Canonical-case variants are frozen from annotations,
not generated answers; they address the observed reference-formatting limitation
without changing the original first-token metric. Weighted mass uses the same
official score rule as the practical endpoint and remains ground-truth-dependent.

## Summaries and descriptive events

This pilot does not have a confirmatory significance endpoint or a tuned event
threshold. Export image-bootstrap pointwise 95% intervals (5,000 draws, seed
2026111708) for continuous D/E/H4 by policy/depth. All comparisons are exploratory,
without multiplicity correction. Include every image/group, not just extremes.

Retain the historical first-token flag (all |I_i|<0.01, D>0.05, E>0.02) as a
secondary continuity diagnostic. Do not transfer its thresholds to log mass or
claim equal statistical meaning on a different response scale.

Separately flag **decoded complementarity** when the quartet score exceeds the
empty and every singleton score, while no singleton improves over empty. Export
the corresponding variant E sign, all generated strings, and a stronger flag
requiring the quartet score to exceed every nonempty proper subset. These are
score-based diagnostic events, not proof that individual tokens contain zero
information. Discrete greedy decoding can produce threshold effects even with
additive underlying logits. Report events at image level and with denominators.

An interesting case must be checked across probability/log scales, frozen
canonical-case and full variant sets, practical answers and numerical profiles.
Before any case follow-up, freeze which cases and which comparisons will be
tested; do not hide reversals or exclude instability. The four-image FP32 subset
is selected before outcomes and may miss interesting events; untested cases
must be labelled unverified numerically.

## Probe, budget and provenance

Technical probe: first two previously used five-image technical-probe examples,
all six existing groups, boundaries 0/24. Compute all coalition variants in
FP16 FlashAttention and audit saved token arithmetic/scoring/completeness.
The decoder engine and variant summation are already tested; additionally
check new inclusion–exclusion code against additive, pure-pair and pure-four-way
synthetic functions. Saved probe rows must cover singleton, pair and triple
variant masses, not only quartet/full/empty. No GPU work on login nodes.

Before main submission, require the complete audited new probe and use its
measured base/variant costs for exact frozen condition/variant-pass counts.
Budget numerical subset work from the completed numerical job 539989, allowing
reference/variant-count differences, 50% headroom and 10 minutes startup. A main
run requests at most four hours on one exclusively allocated H100. If projection
exceeds that ceiling, split allocations without dropping examples or endpoints.
Save manifests, source/environment hashes, configuration, progress, per-token
log probabilities, generated outputs and separate model/teacher/generation/variant
times. Exclude warm-up/structural checks from reported condition timing.

A PBS `afterok` CPU continuation may apply the same gate and submit the main
pilot automatically after the probe. It reserves no GPU, has a 10-minute ceiling,
and records the submitted main ID or failure reason. Dependency completion does
not replace audit/source/budget checks. No new-image confirmation is triggered.

## Interpretation and next decision

Deep empty visual sets retain image-conditioned text and shallow caches. Quartet
retention is a severe, potentially out-of-distribution intervention; the model's
ability to answer from OCR alone matters. The question-top selector uses layer-2
question-query attention and is diagnostic at boundary 0. Positive E/H4 need not
mean shared coding, conditional dependence, correlation or useful answer recovery.

After calibration, assess effect sizes, numerical stability and practical answer
changes. Only then fix a narrow hypothesis, thresholds if justified and an
image-level endpoint for **new image-disjoint confirmation**. The untouched 300
images can support that separate experiment; do not automatically launch it or
pool adaptive samples with the old 200-image estimate. If this pilot supplies no
robust joint-content evidence, retain the validated measurement study as a
complete project contribution and report the joint-coding result transparently.
