# Outcome-selected case diagnostics, 17 November 2026

This follow-up is fixed before the new precision measurements. It is explicitly
outcome-selected: include **all four images** with decoded-complementarity events
in pilot 541535 (35890, 36413, 37951, 37906), not a random or held-out sample.
The eight original flagged quartets are frozen in `selection.json`. Include
**all six original quartets per image**, all 16 subsets, empty/full controls,
deduplicating conditions, so nonflagged candidate controls remain visible.
Do not drop a case if its precision result changes.

Use boundary **0 only**, the boundary of all observed events. Preserve exact
OCR prompt, image hash, target, annotation-derived EOS variants/weights, candidate
IDs, original positions, checkpoint revisions and generation policy. Reuse the
original FP16 FlashAttention data as baseline; run **FP16 eager and FP32 eager**
on identical conditions, with greedy generation and every variant on every subset.
This separates backend differences from arithmetic differences. FP32 casts already
loaded weights/vision encoder and does not recover checkpoint precision.

## Existing-data minimal-subset analysis

For each quartet, list all subsets and their score, answer and response metrics.
Report the minimum size of any subset exceeding the empty score, and separately
the minimum size reaching at least the quartet's score when the quartet improves
on empty. Also list every **inclusion-minimal** improving subset: it improves on
empty while none of its proper subsets does. Nonmonotonic responses are allowed;
minimum-cardinality and inclusion-minimal need not coincide. Do not pick a single
favorable pair when multiple subsets qualify.

For each inclusion-minimal subset, export singleton probability gains, joint gain,
excess over summed singleton gains and its full inclusion–exclusion term. Use
weighted/unweighted variant probability, canonical-plus-capitalized probability,
first-token probability and log counterparts. Original first-token definition
remains unchanged. A singleton with zero greedy-score gain may still substantially
increase correct-answer probability; report that explicitly. No new negligibility
threshold is tuned from these four cases.

## Fixed numerical comparisons

Evaluate all 24 quartet candidates and their coalitions across all profiles. For
each of the eight original flags, record whether decoded complementarity survives,
whether minimal successful subsets change, generated-answer/score changes, and
sign/magnitude of functional contrasts on both probability and log scales.
Apply the same summaries to the nonflagged groups, including newly appearing
flags. Keep original pair/subset IDs fixed when comparing precision; separately
report newly minimal subsets under each profile.

There is no population bootstrap or confirmatory significance test on these
selected cases. Counts are diagnostic, not a frequency estimate. Numerical
agreement supports case reproducibility but cannot establish the mechanism or
Shannon/PID synergy. Discrete greedy decoding can yield complementarity through
thresholding; severe retain-only interventions may be out of distribution.

## Execution and provenance

Reuse validated runner, independent CPU condition/scoring/variant audit and
exclusive H100 guard. No new packages/assets or upstream modifications. Save
source hashes, frozen inputs, GPU/environment evidence and separate timing/memory.
Use prior measured per-condition/per-variant costs from job 539989 to budget
both profiles, with 50% headroom plus 10 minutes. Request a one-hour allocation
only if that projection fits. Launch from a login node, not nested qsub from a
compute job (the earlier nested submission failed). Generate the final comparison
on CPU and validate JSON serialization. Preserve failed logs if recovery is needed.

Only after these diagnostics can a separate image-disjoint confirmation endpoint
be fixed. No automatic new-image experiment or sample expansion is authorized
by this script; it tests these four cases and their controls only.
