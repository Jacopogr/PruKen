# TextVQA-400 full-model baseline evidence — 2026-11-18

PBS job `551315.hpc3-head1.unitn.it` ran the full LLaVA-1.5-7B model on the 400
questions of the [sample manifest](../../subset.json) on an NVIDIA H100 NVL
(shared node, H100 with the most free memory; see `gpu-candidates.csv`).
Code was commit `b9ed466` plus the uncommitted changes in `source.patch`, which
are the shared-node GPU selection committed together with these results.

| Metric | Value |
| --- | --- |
| Questions | 400 |
| Accuracy (official TextVQA) | 57.08% |
| Score 1.0 / 0.9 / 0.6 / 0.3 / 0.0 | 204 / 13 / 14 / 14 / 155 |
| Score-1 examples also in TextVQA-200 | 99 |
| TextVQA-200 shared answers identical to the 2026-11-15 run | 200 / 200 |
| Score-1 examples whose re-tokenized answer differs from `reference_ids` | 3 |
| Inference / model load | 57.1 s / 32.4 s |

Contents:

- `full/answers.jsonl`, `full/per_example.json`, `full/summary.json`: answers,
  per-example scores, timings, memory peaks and generated token ids; model paths
  in the summary are repository-relative.
- `selection.json`: score distribution and reproducibility check produced by
  `select_examples.py`.
- `score1_examples.json`: the 204 score-1 examples in sample order, with answer,
  rendered prompt and `reference_ids` for teacher forcing (see the
  [experiment guide](../../README.md#teacher-forcing-references)).
- `environment.txt` (pip freeze), `git-head.txt`, `source.patch`,
  `source.sha256` (patched LLaMA module), `gpu-candidates.csv`.

Timings come from a shared node and may be noisy; answers and scores are not
affected. Check the archive from the repository root:

```bash
(cd experiments/textvqa400/results/2026-11-18 && sha256sum --check SHA256SUMS)
```
