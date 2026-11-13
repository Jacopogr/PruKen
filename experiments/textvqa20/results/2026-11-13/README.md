# TextVQA-20 baseline evidence — 2026-11-13

Small, versionable evidence bundle for PBS job `514037.hpc3-head1.unitn.it`.
The run completed successfully on an NVIDIA H100 NVL. See the
[results report](../../RESULTS.md) for measurement definitions and limitations,
and the [experiment guide](../../README.md) to reproduce the experiment.

| Run directory | Method | Seed | Examples | Accuracy |
|---|---|---:|---:|---:|
| `full/` | Full model | 0 | 20 | 41.0% |
| `divprune_random-0/` | DivPrune + Random | 0 | 20 | 51.5% |
| `divprune_random-1/` | DivPrune + Random | 1 | 20 | 46.5% |
| `divprune_random-2/` | DivPrune + Random | 2 | 20 | 46.5% |

These are the first 20 examples in the official question file, not a random
representative sample. The results validate the pipeline; they do not establish
that pruning is generally more accurate or faster.

## Contents

Each run directory contains:

- `answers.jsonl`: the 20 model answers and original OCR prompts, in evaluation order.
- `per_example.json`: native question IDs, individual scores, timing, memory,
  rendered prompts, prefill lengths and selected visual-token indices.
- `summary.json`: aggregate measurements, model revisions, precision, generation
  settings and library versions.

Shared evidence:

- `comparison.json`: comparison and the recorded linear projection to 5,000 examples.
- `subset.json`: sample IDs, input prompts and image hashes captured with the run.
- `environment.txt`: the identical environment freeze shared by all four processes.
- `scheduler.json`: selected final PBS status/resource fields, including exit status 0.
- `run.py`: runner snapshot captured at job start, retained as historical evidence;
  use `experiments/textvqa20/run.py` through PBS for execution, not this snapshot.
- `source.patch`: tracked changes recorded at job start, relative to the original
  project HEAD; do not apply it on top of the current repository.
- `provenance.json`: original project/upstream commits, source hash, original
  artifact hashes and a description of export transformations.
- `SHA256SUMS`: hashes of every other file in this bundle, including this README.

## Export and verification

The source is `artifacts/run-514037.hpc3-head1.unitn.it/`. Answer files,
per-example records, comparison, subset and captured source files are copied
byte-for-byte. Numeric measurements are unchanged. Only absolute model paths
in summaries are converted to repository-relative paths. The four identical
pip freezes are stored once, with the local FlashAttention wheel URI replaced
by its official release URL. PBS environment variables and user-specific paths
are excluded; scheduler fields come from an explicit allowlist.

The export was checked against the original artifacts: 80 answers, matching
IDs/prompts across runs, aggregate scores/times/memory, and pruning counts and
index bounds. Scores were recomputed using the vendored TextVQA evaluator and
the original local validation annotations. No GPU inference was rerun for export.

To check the bundle after cloning, from the repository root:

```bash
(cd experiments/textvqa20/results/2026-11-13 && sha256sum --check SHA256SUMS)
```

This checks file integrity, not an independent rerun of the model. Ground-truth
annotations, image files and model weights remain outside Git. Follow
[DATA_DOWNLOAD.md](../../DATA_DOWNLOAD.md) to retrieve them for independent scoring
or inference. TextVQA prompts are derived from Singh et al., *Towards VQA Models
That Can Read* (2019), [TextVQA](https://textvqa.org/dataset/), CC BY 4.0, using the
[official LLaVA evaluation package](https://github.com/haotian-liu/LLaVA/blob/main/docs/Evaluation.md).
