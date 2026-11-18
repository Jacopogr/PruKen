# TextVQA-400 full-model baseline

Doubles the [200-question pilot](../textvqa200/README.md) to obtain more examples
on which the full model scores 1, for the token-interaction pilot. Only the full
model is run; the pruning comparisons stay in `textvqa200`.

## Protocol

- Same seed (`20261114`) and procedure as `textvqa200/prepare.py`, with 400
  questions. The first 200 draws equal the 200-question pilot, so that sample is
  a strict subset; `prepare.py` asserts this and marks each example with
  `in_textvqa200`.
- Runner identical to `textvqa200/run.py` apart from paths and sample size:
  LLaVA-1.5-7B, original OCR prompts, `vicuna_v1`, FP16, batch 1, greedy decoding,
  max 128 tokens, official TextVQA evaluator.
- GPU allocation reuses `textvqa200/gpu_guard.py` (exclusive node, one H100).

## Run

From the repository root on the cluster, with the environment and data of the
earlier baselines already in place:

```bash
python3 experiments/textvqa400/prepare.py
qsub experiments/textvqa400/baseline.pbs
```

Output goes to `artifacts/baseline400-<PBS_JOBID>/`. At the end the job runs
`select_examples.py`, which:

- verifies the 400 answers against the manifest and the prefill traces;
- compares the 200 shared questions with the archived answers in
  `textvqa200/results/2026-11-15/full/` (reproducibility check; differences are
  listed, not fatal);
- writes `selection.json` (score distribution, counts) and
  `score1_examples.json` (score-1 examples in sample order, with answer,
  rendered prompt and generated token ids).

## Teacher-forcing references

Use `reference_ids` from `score1_examples.json`, not a re-tokenization of
`answer`. LLaMA's tokenizer can split the decoded text differently from the
generated sequence (notably the leading-space piece), so the "first answer
token" would no longer be the one the model produced. `run.py` therefore stores
per example:

- `output_ids`: raw generated ids (generation from `inputs_embeds` returns only
  new tokens), including the final `</s>`;
- `reference_ids`: `output_ids` without a leading `<s>` or trailing `</s>`/pad;
  decoding it reproduces `answer` (asserted during the run);
- `retokenized_ids` and `retokenization_matches`: diagnostic comparison with
  `tokenizer(answer, add_special_tokens=False)`.

`selection.json` reports `token_ids_available` and how many score-1 examples
would get a different reference if re-tokenized. Runs made before this change
contain no ids: `select_examples.py` still works on them but prints a warning,
and the full model must be rerun before the examples are used as references.

Expected cost: about 1 minute of inference plus model loading (the 200-question
full run took 26.9 s of inference).
