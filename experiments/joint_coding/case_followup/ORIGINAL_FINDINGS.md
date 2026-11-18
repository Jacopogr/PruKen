# Minimal subsets in the original FP16 FlashAttention data

Exploratory diagnostics on four images selected by their prior outcomes.
All 24 quartet controls and all subsets were reanalysed from the saved pilot;
no new GPU inference was needed. These results precede the new precision check.

| Question | Quartet policy / repeat | Target | Minimum size reaching quartet score |
|---|---|---|---:|
| 35890 | uniform / 0 | lufthansa | 2 |
| 35890 | question_top / 0 | lufthansa | 2 |
| 36413 | diverse / 1 | absinthe | 3 |
| 37951 | question_top / 0 | borosilicate | 2 |
| 37951 | question_top / 1 | borosilicate | 2 |
| 37906 | diverse / 0 | toronto star | 2 |
| 37906 | question_top / 0 | toronto star | 2 |
| 37906 | question_top / 1 | toronto star | 3 |

Every listed quartet scores 1.0. Empty and singleton scores are 0 except the
Absinthe case, where empty scores 0.3 and singletons score at most 0.3.
All qualified inclusion-minimal subsets (including additional triples in some
groups with successful pairs) are saved, together with all answers and continuous
probability/log contrasts, in `original_analysis/minimal_subsets.json`.

Examples on weighted answer-set probability scale (percentage-point gains
relative to empty; excess subtracts the sum of singleton gains):

| Question / subset | Singleton gains | Joint gain | Excess |
|---|---|---:|---:|
| Lufthansa / [549,573] | +1.87, +10.06 | +55.72 | +43.80 |
| Absinthe / [246,249,340] | −0.51, +2.47, −1.45 | +25.13 | +24.62 |
| Borosilicate / [2,559] | +4.57, +8.87 | +18.03 | +4.59 |
| Toronto Star / [65,496] | +0.74, +3.04 | +7.91 | +4.13 |

These examples show why zero singleton score gain must not be called zero
singleton information. In the Lufthansa example, one singleton increases accepted-
answer mass by about 10 pp while still generating a wrong answer. Decoding can
cross a decision threshold only when evidence is combined.

All 21 inclusion-minimal improving subsets across the eight groups have positive
weighted-probability excess in the original data, but log-scale excess is not
uniformly positive. In particular, the Borosilicate pair [2,559] has **negative
log excess (−0.225)** despite positive probability excess. Such scale dependence
precludes an unqualified information-theoretic synergy claim.

The current practical question is whether these fixed examples, subset IDs,
answers and continuous functional effects reproduce under matched-backend FP32.
Their selection by prior outcomes, OCR access, severe token retention and one
model/dataset remain limitations even if precision checks pass.

Reproduction on CPU:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python \
  experiments/joint_coding/case_followup/analysis.py \
  --manifest experiments/joint_coding/case_followup/manifest.json \
  --original artifacts/joint-coding-main-541535.hpc3-head1.unitn.it/results/conditions.jsonl \
  --output experiments/joint_coding/case_followup/original_analysis
```
