# Audit of the upstream sequence-metric claim

Reviewed 2026-11-16. Source snapshot imported at
`75909b2936a13d7214e83514f0bc0cb9cc91139e`; attribution/license in
[UPSTREAM.md](../../UPSTREAM.md). No upstream source changes for this experiment.

## What is explicit

- [Paper v2, Appendix 12 / Figure 14](https://arxiv.org/html/2512.07580v2#S12)
  describes an alternative based on averaging reference-token probabilities
  along the generated sequence, reports a depth decline, and compares standalone
  versus marginal contribution. It does not describe joint sequence log likelihood
  as the evaluated metric. These reported results have not been independently
  reproduced here.
- Imported `llava/eval/llava_tokenizer.py:98–99` takes
  `tokenizer.encode(gt_label, add_special_tokens=False)[0]`.
- `scripts/v1_5/cal_info/textvqa.sh` requests first-token logits for no visual
  tokens and 2x2 windows using the official OCR question file.
- `modeling_llama_self.py`'s greedy loop saves `next_token_logits` while
  `first_output` is true, then clears that flag. The recorded logits are for the
  initial prediction, not a sequence trace.
- Searches across the imported Python/shell sources for sequence-level metric
  names, target handling and saved logits did not identify a separate implementation
  of Figure 14. Absence from this identified path is not proof that no author
  implementation exists elsewhere.

## Unresolved from the available implementation

The exact reference-prefix policy, handling of generated/reference length mismatch,
EOS and standalone boundary pieces in Figure 14 cannot be established from the
located code. We therefore do not label a newly chosen definition as an exact
replication. No author correspondence was sent.

## Explicit operational metrics implemented here

1. **Primary**: probability of the original first reference token. Same target
   rule as imported code, including standalone boundary piece 29871; evaluated
   from prompt-prefill logits. Parallel teacher-forced first-position differences
   are recorded rather than silently replacing that primary computation.
2. **Teacher-forced arithmetic mean**: average target-token probability conditional
   on its correct preceding reference tokens. This is not claimed as Figure 14.
3. **Joint reference log likelihood**: sum of the same conditional log probabilities,
   and its mean per token. Reference EOS is excluded; token IDs are fixed before
   inference. A secondary mean excludes standalone piece 29871 only; it is not
   described as eliminating every nonsemantic token.
4. **Generated-prefix diagnostic**: reference-token probability at each available
   aligned position along greedy generation. Average only over available positions;
   report reference coverage and do not treat partial averages as complete or
   directly comparable to the full teacher-forced metric. Never continue after EOS
   merely to complete the reference. This is an explicitly defined approximation
   to the broad description, not an exact reproduction.
5. **Actual output**: greedy generation with EOS/128-token limit, scored against
   all ten annotations with the vendored TextVQA evaluator. Capped outputs are
   flagged, not silently considered complete.

Reference tokens are teacher-forced, not sampled. Image/prompt state computation
and the pruning intervention stay causal. No full-model answer-prefix cache is
used in the pruned suffix. In incremental generation, layers before the pruning
boundary retain their full prompt cache while layers at/after it keep only the
selected visual rows, matching a one-boundary pruning intervention. Consequently
new answer tokens can still access visual evidence in shallow layers; this is
not an experiment that removes all image dependence from the model.
