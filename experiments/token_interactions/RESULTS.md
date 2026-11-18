# First pair-interaction exploration — 2026-11-15

Job `530759.hpc3-head1.unitn.it` completed with **PBS exit 0** on
`hpc3-g05-n02`, from 16:34:29 to 16:49:02 CET. Reported walltime: **14:32**.
The exclusive-node GPU guard passed, selecting one H100 NVL. The shared-node
inventory issue is not resolved by this successful exclusive run.

Completed: **200 questions, 199 images, 50,000 conditions and 16,000 pair/depth
observations**. There are 16 distinct candidate pairs per question, reused at
five boundaries, so the 16,000 observations are not independent pairs/images.
All 1,000 full-retention suffix checks exactly reproduce unmodified logits
(maximum logit/probability error zero). The independent CPU audit passed on
manifest, completeness, targets, positions, probabilities/log-probabilities,
pair arithmetic and validation coverage. It did not rerun GPU inference.

The technical probe (`530750`) had already verified cached-prefix versus
uncached pair intervention and repeatability with zero observed error on five
questions at boundaries 0 and 24.

## Main observations

The primary interaction is J=f(ij)-f(i)-f(j)+f(empty), where f is the probability
of the fixed first reference-answer token. The following table combines both
geometry categories. Units are **percentage points of answer-token probability**,
not TextVQA accuracy and not a percentage change relative to the empty condition.

| Boundary | Pair observations | Mean absolute J (pp) | Largest positive J (pp) | Low-isolated/high-joint events |
|---|---:|---:|---:|---:|
| 0 | 3,200 | 0.185657 | 11.275816 | 0 |
| 8 | 3,200 | 0.020953 | 3.754392 | 0 |
| 16 | 3,200 | 0.007247 | 0.374225 | 0 |
| 24 | 3,200 | 0.006869 | 0.701359 | 0 |
| 28 | 3,200 | 0.007276 | 0.406909 | 0 |

The fixed event requires both absolute isolated gains below 1 pp, joint gain
above 5 pp, and J above 2 pp. **No sampled pair satisfies all conditions.**
This is a descriptive null result for that event under this protocol. There
are nonadditive effects, including large positive effects at boundary 0, but
the strongest examples involve tokens that already have appreciable isolated
contributions. They do not satisfy the central 'individually negligible but
strong together' criterion.

For example, question **38327**, adjacent original patches **546/547** at
boundary 0: empty probability 28.16%; isolated gains +2.68 and +6.95 pp;
joint gain +20.90 pp; interaction **+11.28 pp**. Thus the combined effect exceeds
the additive prediction, but neither token is individually negligible by the
predeclared threshold. This is a selected extreme for inspection, not a typical
example or a confirmed biological/information-theoretic coding mechanism.

Among pairs with both isolated gains below 1 pp, the largest joint gain is
1.93 pp at boundary 0, 1.08 pp at 8, 1.15 pp at 16, 0.79 pp at 24 and 0.38 pp
at 28. We do not change the original thresholds after observing these results.

Mean absolute interactions are much smaller at late boundaries than at 0.
The nonzero late values need precision/perturbation controls before being
interpreted as meaningful residual dependence. A no-op validation error of
zero does not bound numerical error when coalition shape/content changes.
No significance, confidence-interval or horizon-location claim is made here.

## Interpretation limits

- This samples only 16 pairs per question, not all 165,600 possible pairs or
  larger coalitions. A pairwise null cannot exclude four-way or larger effects.
- Original reference OCR remains in the prompt. First-token probabilities can
  miss evidence required later in an answer. No complete-answer scoring was run.
- Text states are held fixed at their unmodified prefix values. At deep layers,
  they already contain visual/OCR evidence: this measures residual utility.
- Preserving positions removes one confound, but keep-only-one/two-token
  suffixes are still severe interventions and may be out of distribution.
- Signed averages can cancel; all raw effects and log-probability interactions
  are retained. The displayed absolute effects summarize magnitude, not synergy.
- Questions/pairs share images and candidates repeat across depth. Do not treat
  16,000 observations as 16,000 independent samples for statistical testing.

## Cost and evidence

Synchronized measured suffix work totalled **719.12 seconds (11:59)**. PBS
walltime also includes model loading/imports, prefix calculations, reference and
validation passes, warm-ups and file writes. No full answers were generated.
The existing FP16/Transformers/FlashAttention environment and frozen manifest
are recorded in the run. No model or upstream code changes were required.

Versionable numeric summary, selected cases, audit result and raw-file hashes:
[exploration_summary.json](exploration_summary.json).
Full local outputs (Git-ignored):
`artifacts/interactions-explore-530759.hpc3-head1.unitn.it/results/`.

## Recommended next step

Before increasing sample size again, use this exploration to define the next
controlled protocol: inspect the strong early cases, test preselected quartets
(including every subset for a few 2x2 groups), and repeat selected examples
without reference OCR. Add precision/perturbation controls for small late effects.
Keep all new measurements separate from this frozen run. Then confirm any
specific surviving hypothesis on new image-disjoint examples with locked rules.
These results do not currently justify a new group-aware pruning claim.
