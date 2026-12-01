# Completed measurement study: defensible project claim

The 200-image experiment supplies one fixed primary diagnostic ranking comparison:
among six visual quartets per image, choose a group using first canonical-token
probability or finite-set answer probability weighted by official TextVQA score.
The latter yields **46.95% vs 41.10%**, a paired **+5.85 pp [2.85, 9.30]** at
boundary 0. The cohort is image-disjoint from preceding exploratory studies;
the comparison, sample/fallback rule and bootstrap were fixed before inference.
The full model scores 64.05% with a different visual-token budget.

The claim is limited to **better task-utility ranking in this diagnostic setting**.
Both measures use reference answers. No deployable pruning method, general
information-theory estimator, shared coding or refutation of the information
horizon has been demonstrated by this contrast.

## What the subsequent checks establish

Component ablations reuse the same 200-image data and are explicitly exploratory:

| Criterion | Selected-answer TextVQA score |
|---|---:|
| First canonical token | 41.10% |
| Canonical sequence, no EOS | 43.95% |
| Canonical sequence + EOS | 44.95% |
| Canonical + uppercase-initial spelling + EOS | 46.80% |
| All frozen spellings + official score weights | 46.95% |

Formatting and termination therefore deserve attention; the combined gain cannot
simply be attributed to semantic multi-token information. Extra aliases do not
provide a uniform advantage. Similar observed scores do not prove equivalence.
See [ABLATIONS.md](ABLATIONS.md) for component contrasts and intervals.

Numerical job **539989**, H100 NVL, completed all 528 conditions in each of three
profiles (FP16 FlashAttention, FP16 eager, FP32 eager), with successful audits,
in 19m57s. Boundary-0 findings:

| Cohort | FP16 FlashAttention | FP16 eager | FP32 eager |
|---|---|---|---|
| 20 images sampled by IDs alone | 0 score difference between selectors | 0 | 0 |
| 13 known score-changing diagnostic cases | 13 improvements | 13 improvements | 12 improvements, 1 tie |

The FP16 FlashAttention repeat reproduces original measurements and answers
exactly on the tested 33 images. In FP32, the first-token selector improves on
question 37951 (`Glass` → `Borosilicate`), eliminating one original gap. The
weighted selector's score advantage does not disappear from the remaining 12
diagnostic cases. Group identities and some generated strings still change.

The two cohorts must remain separate: the diagnostic13 were selected because of
their favorable original outcomes. They do not estimate a population effect;
the random20 contain no original score-changing case. This is a numerical stress
check, not a full FP32 rerun of the 200-image primary contrast. New matched
FP32/FP16 weighted log-mass differences exceed the original two-image probe's
0.03286-nat observation, illustrating why that value was never an error bound.
The original pointwise interval is not an interval for an unmeasured FP32 effect.

## Compact presentation narrative

1. Motivation: measuring individual-token utility may miss useful coalitions;
   first check whether the response metric measures task-relevant changes.
2. Controlled setup: fixed OCR prompts, intervention boundary, candidates and
   references; vary the response metric, preserve original first-token measure.
3. New-image result: show the 200-image paired primary effect and actual scores.
4. Explanation and controls: component ablations, numerical cohorts and limits.
5. Joint-contribution study: all-subset answer-set measurements on an explored
   pilot, with E, H4 and decoded complementarity kept distinct. Treat pending
   results as pending; a new-image hypothesis follows calibration only.

The scientific contribution can stand as a measurement-validity study even if
the joint-coding pilot yields no robust content-level interaction. A positive
pilot would motivate a separate frozen, image-disjoint confirmation.

## Evidence

- [Full confirmation results](RESULTS.md) and frozen [protocol](PROTOCOL.md).
- [Primary/depth figure](results200/oracle_comparison.pdf).
- [Ablation exports](ablations_results/analysis.json).
- [Numerical follow-up exports](robustness_results/analysis.json), all profile
  audits/configurations and selections with checksums.
- [Joint-contribution pilot protocol](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/joint_coding/PROTOCOL.md).

All numerical controls use the same loaded checkpoint weights; casting to FP32
does not reconstruct weight precision absent from the checkpoint. Retain-only
quartets are severe interventions. Deep empty states retain earlier visual
evidence, and the paper itself already discusses a sequence diagnostic. The
new study must not be described as its exact reproduction.
