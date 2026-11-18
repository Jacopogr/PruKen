# No-OCR quartet exploration — 2026-11-15

Job `530826.hpc3-head1.unitn.it` completed with **PBS exit 0** on
`hpc3-g05-n02`, 17:25:24–17:56:54 CET on 2026-11-15. PBS walltime: **31:28**.
The exclusive-node guard passed and one H100 NVL was selected by UUID.

**200 questions, 199 images, 122,000 conditions and 8,000 quartet/depth records**
are complete. Each question has eight fixed quartets, reused at five boundaries:
1,600 distinct question/quartet combinations, not 8,000 independent groups.
All 16 subsets per quartet and all full/empty controls are present.

The automatic audit passed, and the post-run audit was repeated successfully.
All 1,000 full-retention checks reproduced unmodified logits exactly (maximum
logit/probability discrepancy zero). Checks cover the absence of supplied OCR,
complete subset sets, frozen targets/manifest, original positions, probabilities,
inclusion-exclusion arithmetic and reconstruction of joint gain. The earlier
five-question GPU probe validated cached versus uncached interventions for every
subset size 0–4, also with zero observed error. No GPU inference was rerun here.

## Main outcome

No group satisfied the fixed **low-singletons/high-joint** event. No group
satisfied the stricter **all-proper-subsets-low/high-joint** event either.
The first requires all isolated gains below 1 probability point in magnitude,
joint gain above 5 points and excess over summed singleton gains above 2 points.
The stricter event additionally requires every pair/triple gain below 1 point
in magnitude and a positive fourth-order term above 2 points.

This is a bounded null result for the sampled groups and declared thresholds,
not proof that joint coding does not exist. We nevertheless observe substantial
nonadditivity in selected early groups, including contributions beyond pairs
and triples. Such effects do not necessarily imply low individual utility.

Units below are **percentage points of first-answer-token probability**, not
TextVQA answer accuracy. H4 is the inclusion-exclusion fourth-order coefficient;
it differs from the total joint gain and the excess over singleton additivity.

| Boundary | Group/depth records | Mean absolute H4 (pp) | Largest positive H4 (pp) | Fixed-threshold events |
|---|---:|---:|---:|---:|
| 0 | 1,600 | 0.18498 | 16.63438 | 0 |
| 8 | 1,600 | 0.03653 | 0.94231 | 0 |
| 16 | 1,600 | 0.01386 | 0.88925 | 0 |
| 24 | 1,600 | 0.01198 | 1.03693 | 0 |
| 28 | 1,600 | 0.00976 | 0.42621 | 0 |

For groups whose four singleton gains all have magnitude below 1 point, the
largest joint gain is 2.68 pp at boundary 0, 1.47 at 8, 0.94 at 16, 0.32 at 24,
and 0.33 at 28. These fall below the predeclared 5-point requirement. Thresholds
were not relaxed after observing these results.

Local 2x2 groups have a larger mean absolute H4 than dispersed groups at boundary
0 (0.28508 versus 0.08488 pp). These are descriptive averages; no uncertainty or
significance analysis was performed. The two distributions and their extrema
should not be interpreted as an established general geometric advantage.

## An early case worth checking

Question **39315**, original patches **539, 540, 563, 564**, local 2x2 group,
boundary 0:

| Quantity | Probability-point change |
|---|---:|
| Singleton 539 | +0.647 |
| Singleton 540 | +1.483 |
| Singleton 563 | +0.565 |
| Singleton 564 | +1.893 |
| Sum of singleton gains | +4.587 |
| Full quartet gain | +12.357 |
| Excess over singleton additivity | +7.769 |
| Fourth-order coefficient H4 | +4.034 |
| Largest absolute proper-subset gain | 7.389 |

This illustrates useful nonadditivity and a positive fourth-order coefficient.
It fails the original event because two singleton gains exceed 1 pp and proper
subsets also carry signal. It is not an example where every smaller group is
uninformative. The case was selected after inspecting extrema, so it needs
precision/perturbation checks and independent confirmation rather than a
population-level inference. All 16 observations are exported in
[case_39315.json](case_39315.json).

Also avoid interpreting the **largest H4** as the strongest beneficial synergy:
question 37927 has H4 +16.63 pp, but the joint gain is +54.41 pp and the singleton
gains sum to +98.18 pp, giving **negative additive excess (-43.77 pp)**. A positive
fourth-order term can coexist with strong lower-order substitutability or
saturation. All interaction orders are needed for interpretation.

## Depth and OCR interpretation

Average fourth-order magnitudes are smaller at late boundaries than at boundary
0. The small residual effects need numerical and intervention controls; exact
no-op agreement does not bound error across different coalition shapes. H4 is
a signed sum of 16 terms and can amplify approximation error. These values are
functional response-scale interactions, not Shannon/PID synergy estimates or
proof of a particular representational code.

No reference OCR line was supplied, but later text states still contain evidence
from earlier processing of the image. This measures residual visual contribution
conditional on those text states. Keep-only-small-subset suffixes can also be
far from normal inference. First-token scoring may miss later answer dependence.

Both the prompt and the candidate group geometry changed relative to the earlier
pair experiment. We cannot attribute any change exclusively to OCR removal.
Within this run, however, singleton, pair, triple and quartet effects are measured
under the same no-OCR prompt and with the same candidate members.

## Cost, evidence and next step

Measured scoring suffix time: **1,720.57 seconds (28:41)**. PBS walltime includes
loading, prefixes, references, validations, warm-up, file writes and final audits.
Existing FP16 LLaVA-1.5-7B/CLIP weights and software versions were reused; no
upstream source changes or model training were needed.

The compact [exploration_summary.json](exploration_summary.json) includes the
numeric summary, selected cases, audit and raw-file hashes. Full original outputs
are local and Git-ignored under
`artifacts/groups-noocr-explore-530826.hpc3-head1.unitn.it/`.

Before increasing group size or sample size again, inspect case 39315 visually
and check its 16 conditions under another numerical precision and intervention
policy. A matched OCR control should reuse these exact quartets. If a specific
interaction pattern survives, freeze a hypothesis/selection rule and confirm on
new image-disjoint examples. Do not keep changing thresholds until an event
appears or infer a deployable pruning benefit from ground-truth-conditioned scores.

No new GPU job was submitted during the audit. No commit or push was performed.

## Matched subset-size analysis

A CPU-only [distributional comparison of sizes 1–4](analysis/README.md) now
includes equal-image weighting, clustered uncertainty, frequency and scale checks,
and exportable figures. It uses the same no-OCR inputs and all subsets of each
quartet; no new model inference was performed.
