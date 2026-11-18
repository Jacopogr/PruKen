# TextVQA-200 baseline evidence — 2026-11-15

PBS job `524559.hpc3-head1.unitn.it` completed on an NVIDIA H100 NVL with exit
status 0. The five runs evaluated the same 200 questions from 199 images and
produced 1,000 answers. See the [results report](../../RESULTS.md) for the
accuracy, timing and memory comparisons and the [experiment guide](../../README.md)
for the submission procedure.

Each run directory includes its original `answers.jsonl` and `per_example.json`,
plus a `summary.json` with repository-relative checkpoint paths. In the answer
files, `question_id` is the image ID expected by the official LLaVA evaluator.
The per-example records contain the native TextVQA question IDs, individual
scores, timings, memory peaks, retained patch indices and observed token lengths.
The [sample manifest](../../subset.json) fixes the question order and hashes.

The shared files record the paired comparison, package versions, PBS resource
allocation, GPU preflight, original audit and source provenance. The export
consolidates the common environment freeze and replaces the local FlashAttention
wheel URI with its installed version. The PBS and GPU reports contain selected
fields. The answers, per-example measurements and comparison match the archived
run byte for byte. All 1,000 scores were checked against the official TextVQA
annotations and the comparison was regenerated from the exported records.

Check the archive and recompute the paired comparison from the repository root:

```bash
(cd experiments/textvqa200/results/2026-11-15 && sha256sum --check SHA256SUMS)
python3 experiments/textvqa200/summarize.py experiments/textvqa200/results/2026-11-15
```

The [data download guide](../../../textvqa20/DATA_DOWNLOAD.md) covers checkpoints,
images, original prompts and scoring annotations. Prompts are derived from Singh
et al., *Towards VQA Models That Can Read* (2019), [TextVQA](https://textvqa.org/dataset/),
CC BY 4.0, using the [official LLaVA evaluation package](https://github.com/haotian-liu/LLaVA/blob/main/docs/Evaluation.md).
