# Measurement components — exploratory analysis, 17 November 2026

All results below reuse the saved 200-image confirmation outputs; no new GPU
inference or outcome-based sample selection is involved. The original primary
+5.85 pp contrast is unchanged. These analyses were specified after that result
was known and must not be presented as a second independent confirmation.

Each metric chooses among the same six quartets; the table reports official
TextVQA score of the chosen quartet's existing greedy answer at boundary 0.

| Selection metric | Selected-answer score |
|---|---:|
| First canonical token | 41.10% |
| Canonical mean/sum log likelihood, no EOS | 43.95% |
| Canonical sequence likelihood, including EOS | 44.95% |
| Canonical + first-character uppercase spelling, including EOS | 46.80% |
| All normalized annotation aliases, no added case variants, including EOS | 43.90% |
| Normalized aliases + first-character uppercase spellings, including EOS | 45.90% |
| All frozen spellings, unweighted | 45.90% |
| All frozen spellings, weighted by official score | 46.95% |

Both mean and sum canonical log likelihood choose exactly the same group for
every image/depth, as required because target length is constant across a given
image's candidates. EOS/no-EOS controls use probabilities from the same saved
EOS-terminated forward pass, avoiding a separate FP16 pass-shape difference.
Token paths are deduplicated when different spellings share a tokenization.

Selected paired component contrasts at boundary 0, in score percentage points:

| Addition/change | Difference | Exploratory pointwise 95% interval |
|---|---:|---:|
| Canonical sequence: add EOS | +1.00 | [0.00, 2.50] |
| Canonical EOS sequence: add capitalized form | +1.85 | [0.35, 3.85] |
| Canonical EOS sequence: add normalized aliases | −1.05 | [−2.85, 0.30] |
| Normalized aliases: add capitalized forms | +2.00 | [−0.20, 4.65] |
| Canonical + case: add normalized aliases | −0.90 | [−2.30, 0.15] |
| Normalized aliases + case: add original spellings | 0.00 | [0.00, 0.00] |
| All spellings: apply official score weights | +1.05 | [0.00, 2.45] |

Intervals use 10,000 paired image-bootstrap draws, seed 2026111704, without
multiple-comparison correction. They are not evidence of equivalence when they
span zero. These are conditional component contrasts, not an additive causal
decomposition of +5.85 pp: components interact, and metrics can pick the same
answer despite different ranks. A zero score difference does not imply identical
selected groups or identical answer strings.

The measured gain does not require adding every answer alias or official score
weights: the canonical-plus-case measure reaches a similar observed score to
the full weighted measure. That numerical proximity does not establish population
equivalence or superiority. Adding aliases can favor groups allocating probability
to low-credit answers; weighting can partly address the mismatch. The result supports studying
reference formatting, sequence termination and endpoint alignment rather than
attributing the improvement solely to multi-token semantics or joint visual coding.

All first-token, unweighted-variant and weighted-variant selections reproduced
the original analysis exactly (3,000 selections across 200 images/five depths).
All mean/sum no-EOS selection identities were verified. Detailed metrics and
contrasts at every measured depth are in `ablations_results/analysis.json`, with
per-image selected groups and answers in `ablations_results/selections.jsonl`.

```bash
module load Python/3.11.3-GCCcore-12.3.0
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python \
  experiments/measurement_confirmation/ablations.py \
  artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it \
  --output experiments/measurement_confirmation/ablations_results
```

The CPU plotting environment lacks `tqdm`, which the original official scorer
imports. The analysis therefore uses the existing inference virtualenv on CPU;
no dependency was installed. Numerical robustness on the new cohort remains a
separate experiment described in [ROBUSTNESS_PROTOCOL.md](ROBUSTNESS_PROTOCOL.md).
