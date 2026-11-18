# Contextual removal pilot

This pilot tests whether low individual contribution can coexist with a harmful
joint deletion when many visual tokens remain. It uses the 20 explored images
from joint pilot 541535 in the same order, including all of its positive and zero
cases without further outcome filtering. It provides calibration for a later
image-disjoint study. See the joint pilot and case follow-up for previous evidence.

## Interventions

For each image, call the vendored DivPrune selector on the 576 projected visual
embeddings and save its ordered top 144. The first 72 define the smaller context.
Draw 24 of those 72 patches without replacement using Python Random and seed
`2026111801:<question_id>`. Partition the draw, in draw order, into six quartets.
These candidate deletion groups are fixed before scoring and shared between both
contexts and both boundaries. Only this set of candidates is compared. This is a
test of removing four more tokens, so final budgets are 68 and 140 respectively.

Evaluate before decoder blocks 0 and 20. At each boundary run the intact prefix,
preserve the original text states and positions, then retain the DivPrune context
or its exact difference with each deletion subset. The context is imposed at the
intervention boundary. This deliberately controls prefix states; it is different
from an early DivPrune pass followed by a second pruning step. The deep empty
control can already have image evidence in text states. Keep the official OCR
prompt, pinned LLaVA-1.5-7B/CLIP, FP16 without quantization, greedy generation and
official TextVQA evaluation. Full, empty and standalone singleton controls are
shared at each boundary. Evaluate every deletion subset for every quartet in
each context. Measure the first canonical token and all existing weighted EOS
answer variants, including for contextual singleton deletions.

## Frozen descriptive comparisons

With context B and scalar response F, a removal loss is
`L_B(D) = F(B) - F(B without D)`. Positive loss means a reduction in the
response. The excess `L_B(G) - sum_i L_B({i})` measures nonadditivity in that
context. Report signs and magnitudes separately for first-token probability,
weighted answer mass, its logarithm and generated TextVQA. The probability
quantities depend on the chosen response scale. Retaining a group against an
empty baseline and deleting it from a large context measure different effects.

Report decoded loss with all four singleton deletions tied with the contextual
baseline, and count these events by image as well as by group. Also save
continuous singleton losses, joint loss and excess for every candidate.
The score test asks about task behavior under this intervention. Claims about
shared information in the representations would require additional evidence.

For each image and boundary choose the candidate quartet with the smallest sum
of its four standalone gains, first using the first canonical token and then
using weighted answer mass. The standalone control is the same empty condition
for all four members. Gains may be negative. Ties prefer the earliest drawn
group. These are ground-truth-dependent diagnostic policies. Also compare a
contextual test that minimizes the sum of four individual deletion losses in
weighted mass, plus the mean score of the six candidate removals as the exact
uniform comparator within this candidate set. Every policy removes four tokens.

The lead descriptive contrast at B=144, boundary 20 is the mean paired TextVQA
score difference after deletion, weighted standalone minus first-token standalone.
Also report the other boundary/budget combinations, average removal loss for
each policy and uniform, and the context-specific group losses. Use equal image
weights and 5,000 pointwise paired bootstrap draws, seed 2026111802. Twenty
previously explored images provide limited precision for sparse score changes.
Report the number of images with changed decisions and improved/equal/worse
scores. No fresh-image hypothesis or cutoff is chosen from the observed results
without labelling the subsequent study separately.

Run two technical images first in the same H100 allocation. Check the teacher-forced
intervention against independent forward hooks for the first answer variant in
each condition, audit the files, and estimate cost before running all 20.
For this FP16 probe, record target probability discrepancies above 0.002 in
`validations.json` and count them in `audit.json`. The logit tolerance of 0.0625
and the token, layer and scoring checks remain required. The V100/eager probe
stopped at a target probability discrepancy of 0.005741 with a logit discrepancy
of 0.015625. This probe policy preserves the discrepancy for review.
The technical images are the first two in the frozen cohort and their technical
rows are excluded from the main summary. The run repeats full-retention checks
and verifies generated answers, retained IDs, and reference arithmetic.
