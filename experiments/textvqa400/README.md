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
  `score1_examples.json` (score-1 examples in sample order, with answer and
  rendered prompt, ready to be used as teacher-forcing references).

Expected cost: about 1 minute of inference plus model loading (the 200-question
full run took 26.9 s of inference).
