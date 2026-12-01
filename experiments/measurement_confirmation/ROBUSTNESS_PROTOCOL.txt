# Post-confirmation robustness and attribution checks

Frozen before new precision outcomes, 17 November 2026. This follows the completed
prespecified 200-image comparison; it does not change its endpoint or sample.

## Numerical robustness

Select 20 question IDs with `random.Random(2026111705).sample(sorted(ids),20)`.
The selection uses IDs only, without conditioning on measured utility, margins
or correctness. Separately include all 13 images where the original boundary-0
weighted-versus-first selection changes the score. The diagnostic selection is
outcome-dependent and must be reported separately. The sets happen to be disjoint:
33 images total. No pooled estimate is an unbiased numerical stability estimate.

Reuse original prompts/OCR, images, references, variants, six quartet IDs, greedy
128-token/EOS policy, original RoPE positions, model revisions and intervention.
Run boundaries 0 (primary diagnostic) and 24 (late-depth control), measuring empty,
full and all six complete quartets; no need to repeat all singleton/triple subsets.
There are at most 528 conditions per profile. All variants are measured on every
condition, including EOS. Compare:

1. FP16 FlashAttention repeat: repeatability versus original output.
2. FP16 eager: backend contrast holding arithmetic precision fixed.
3. FP32 eager: arithmetic contrast holding backend fixed.

The FP32 run casts already loaded model/vision weights. It cannot recover lost
checkpoint weight precision. Both original first-token and weighted-variant
selectors are reranked, and all six candidates are greedily generated in each
profile, so neither endpoint is selectively validated. Keep full-retention
structural checks, frozen-input/condition/scoring audits and all warnings.
The base decoder engine is unchanged; the runner's new optional candidate-only
filter is also applied independently by the completeness verifier.

For each cohort, boundary and profile, report selected groups and actual score
of both selectors, paired score differences/counts, changed ranks, answer/token
changes, score changes and metric differences. Evaluate ranks against the fixed
original decoded scores as a separate diagnostic to distinguish ranking changes
from precision-dependent generation. All comparisons are descriptive; do not
pretend a 20-image null result proves numerical equivalence or that a 13-case
positive result confirms a population effect. Missing/failed profiles remain
incomplete. A two-hour exclusive H100 request covers this reduced task; record
actual timing, peak memory and projected cost rather than assume all FP32 work
costs the same as FP16.

## Attribution ablations on saved data

These are post-run exploratory analyses on the same 200 images, not independent
confirmation. Reuse all recorded variant per-token likelihoods without GPU work:

- First canonical token.
- Canonical mean/sum log likelihood excluding EOS.
- Canonical exact sequence including EOS.
- Canonical plus first-character uppercase form, EOS-terminated.
- All normalized annotation aliases, without added capitalization.
- Normalized aliases plus their first-character uppercase forms.
- All previously frozen annotation-derived spellings, unweighted.
- The same full variant set weighted by official TextVQA score.

Deduplicate token paths; aliases associated with one path do not count twice.
EOS/no-EOS controls use token probabilities from the SAME recorded EOS forward
pass to avoid differing FP16 pass shapes in that comparison. Mean versus sum
canonical log likelihood must give identical within-image ranks (constant target
length across candidates). EOS may change rankings, unlike this length rescaling.
Compare each selector on the same six quartets, using the established tie rule.
Pointwise paired image-bootstrap intervals use 10,000 draws, seed 2026111704;
all remain exploratory, without multiplicity correction.

Evaluate fixed component contrasts rather than crediting the full +5.85 pp to
one change. Interacting components and one dataset/model/intervention mean these
are conditional ablations, not a universal causal explanation. Annotation aliases
and weights remain ground-truth-dependent diagnostic inputs. Continue towards a
joint-coding study only after interpreting these measurement checks; no automatic
sample expansion or new pruning claim is part of this job.
