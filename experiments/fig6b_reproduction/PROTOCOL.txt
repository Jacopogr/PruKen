# Fig. 6b reproduction with three visual-information estimators

Frozen 2026-11-28, before any inference on this sample.

## What the paper shows

[Paper v2, §3.3, Fig. 6b](https://arxiv.org/html/2512.07580v2#S3.F6): LLaVA-1.5-7B on TextVQA val with OCR prompts.
At decoder layer K ∈ {0, 1, 3, 10, 16, 20}, the 576 visual tokens are ranked by Eq. 6. Eq. 6 is the change in the
prefill probability of the first token of the ground-truth answer when only one 2×2 window is kept. The
lowest-information 88% or 75% of tokens are removed (keeping 72 or 144), and the generated answers are scored. The
unpruned score is 58.3. Reported first-token bars (keep 72 / keep 144): K0 57.6/59.1, K1 61.4/61.3, K3 61.7/61.5,
K10 61.9/61.5, K16 61.2/61.3, K20 60.9/60.9. [Appendix §12, Fig. 14 left](https://arxiv.org/html/2512.07580v2#S12)
reports a sequence-level metric ("average probability of ground-truth tokens across the entire generated sequence")
at K3/K10 that does worse than the first token (60.4/60.4 at K3 and 60.7/61.0 at K10, keeping 72/144).

## Sample

1,000 of the 5,000 official val questions, drawn uniformly without replacement (seed 2026112801), using the
upstream OCR prompt file (`artifacts/questions.jsonl`). Several questions may share an image. No exclusions and no
selection on model outcomes. Unlike earlier PruKen cohorts, images seen in previous studies are **not** excluded,
because this study targets the paper's population. Contrasts between C and A are therefore not confirmatory
relative to earlier PruKen findings.

Target answer for every criterion: the upstream `textvqa_best_answer` rule. This is the normalized answer with the
highest TextVQA soft score (equivalently the most frequent one). Ties are broken lexicographically; upstream breaks
them by hash order. If the winner is empty, the most common raw answer is used. Token IDs come from the
SentencePiece tokenizer without special tokens, including the standalone `▁` piece (29871) when present, as upstream
does.

## Intervention and decoding

FP16, FlashAttention 2, vicuna_v1, greedy until EOS or 128 tokens. Pruning happens before decoder layer K: layers <
K see the whole multimodal prompt, and from layer K on only the kept visual rows remain, with their original RoPE
positions. During decoding, layers < K keep the full prompt cache (as in upstream). Code paths:
`criterion_budget/run.py` (`maps_for_sets`, `generate`) and `measurement_validity/engine.py`.

## Window scores (144 windows of 2×2 patches at each K)

- **A, first token (paper Eq. 6).** p(y₁) at prefill with only the window kept. Subtracting p_text is constant
  within a question and does not change the ranking.
- **C, ours.** log Σ over two token paths of p(path), computed with teacher forcing. The paths are the target and
  the target with a capitalized initial letter, each followed by EOS and deduplicated by token IDs.
- **S, appendix sequence (free-running).** Only the window is kept from layer K on, and the model decodes greedily.
  At step t (t < length of the reference) we record p(y_t) under the window's own generated prefix. S is the
  arithmetic mean of these probabilities over steps up to and including the first step that emits EOS. This
  implements the paper's wording and its explanation that the metric suffers from error propagation. It is not a
  verified copy of the authors' code; none was found ([audit](../measurement_validity/UPSTREAM_METRIC_AUDIT.md)).

Each map is expanded to 576 patches. The kept tokens are the first 72 or 144 of NumPy `argsort(-scores)`, as in
upstream `modeling_llama_self.py`. A secondary **Random** arm keeps 18 or 36 random windows (seed 2026112802 plus
question ID, nested across budgets). The unpruned model is decoded once per question.

## Outcomes and analysis

The outcome is the official TextVQA soft score of the generated answer against all 10 annotations. Every
generation is included, even capped ones. Intervals are 95% percentile bootstrap intervals with 10,000 draws (seed
2026112803), resampling **images** so that questions on the same image move together.

Prespecified primary contrasts:

1. **Reproduction:** A at K10 keeping 144, minus unpruned. The paper's headline cell; reproduced in direction if
   the lower bound is > 0.
2. **Estimators:** C − A and S − A, each averaged within question over the 12 layer × budget cells.

Secondary and pointwise: C − S, each criterion minus unpruned and C − A / S − A in every cell, A − unpruned
averaged over K1–K20, Random, and the overlap of selected patches with A. Absolute scores are compared to the
paper's numbers only descriptively: our sample is 20% of val, and sampling error is about ±1.5 pp.

## Validation

On the first 2 manifest entries, at every K:

- upstream `modeling_llama_self.py` singleton probabilities agree with A;
- the upstream argsort picks the same token IDs;
- Engine prefill agrees with native hooked logits (keep-72 A selection and the empty set);
- the batched free-running S agrees with an independent per-window Engine decoding for windows 0, 66 and 143.

On every question and K, S's first step must equal A. Tolerance is 0.005 absolute probability; a failed check stops
the job.

## Running

From the repository root:

```bash
qsub experiments/fig6b_reproduction/freeze.pbs                       # writes input.json and extracts images
qsub -v START=0,STOP=4 experiments/fig6b_reproduction/run.pbs        # pilot: checks + timing
for s in 0 250 500 750; do qsub -v START=$s,STOP=$((s+250)) experiments/fig6b_reproduction/run.pbs; done
qsub experiments/fig6b_reproduction/analyze.pbs                      # results/ (PARTIAL=1 for interim looks)
```

Per-question records go to `artifacts/fig6b-reproduction/records/`, and job logs, GPU guard output, environment and
source hashes go to `artifacts/fig6b-reproduction/jobs/<PBS_JOBID>/`. Interim looks are for monitoring only; the
sample size is fixed at 1,000.
