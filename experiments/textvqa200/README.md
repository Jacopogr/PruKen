# TextVQA-200 pilot

This pilot extends the verified [20-question baseline](../textvqa20/README.md)
without modifying its scripts or archived evidence. Its purpose is to estimate
accuracy changes on a larger sample and separate the two pruning stages.

The first pilot completed successfully on 2026-11-15; see
[RESULTS.md](RESULTS.md) for the verified measurements and
[STATUS.md](STATUS.md) for job/allocation history.

## Fixed protocol

- Sample 200 distinct question records uniformly without replacement from the
  5,000 official validation prompts: Python `random.Random(20261114).sample`,
  then sort source indices to fix evaluation order. No filtering by model outcomes.
- The resulting sample contains 199 distinct images. The manifest records native
  question IDs, source indices, image hashes, source/annotation/subset hashes and
  any overlap with the original 20 questions. It is the authoritative sample.
- Keep the original OCR prompts, `vicuna_v1`, FP16 without quantization, batch 1,
  FlashAttention 2.5.9.post1, greedy decoding, one beam, max 128 tokens.
- Run five separate processes in order: full model; DivPrune only (seed 0);
  DivPrune + Random (seeds 0, 1, 2).

| Method | Upstream layers | Retained visual tokens |
|---|---|---|
| Full | none | 576 throughout |
| DivPrune only | `[0]` | 284 throughout |
| DivPrune + Random | `[0,20]` | 284 in layers 0–19; 38 in layers 20–31 |

The two-stage configuration comes from the official DivPrune + Random script.
The DivPrune-only control isolates the effect of the second stage; it is not a
comparison at equal compute budget. No new upstream source modification is needed.

Each process performs one complete warm-up generation and then resets its RNGs.
Loading, preprocessing/H2D and synchronized GPU inference are measured separately.
Allocator peaks include weights; peak reserved memory is also saved. Audit hooks
are present in all methods. Loading order and filesystem caches affect load times.

Every example must have exactly one image marker at offset 35 and 576 original
patches. Hooks verify all 32 prefill lengths. Retained index counts, uniqueness
and bounds are checked, and the summarizer verifies identical first-stage
DivPrune selections between the control and all three two-stage runs.
Second-stage indices address the **sorted** DivPrune survivors: original patch
indices are also saved, so later spatial analyses can recover row/column as
`index // 24` and `index % 24`. This pilot does not implement spatially balanced
sampling.

## Prepare and submit

From the repository root on UniTN HPC, first follow the existing
[data download guide](../textvqa20/DATA_DOWNLOAD.md) and environment setup.
Existing local checkpoints and the official image archive are reused.

```bash
python3 experiments/textvqa200/prepare.py
qsub experiments/textvqa200/baseline.pbs
```

The new data are stored under `artifacts/textvqa200/`; the original
`artifacts/subset.jsonl`, `artifacts/images/` and `experiments/textvqa20/` are
unchanged. Preparation checks the original question-file hash and refuses to
replace a different existing pilot manifest.

The PBS script requests one H100 on any compatible node, 4 CPUs, 64 GiB host
RAM and one hour, with **exclusive node placement**. This reserves one GPU in
PBS accounting but prevents other jobs from sharing the entire node; it does
not provide the utilization savings of a correctly isolated shared-node job.
The initial fixed-host, two-GPU constraint is removed.

Before inference, `gpu_guard.py` queries its own running job through PBS JSON
and requires `place=excl`/`exclhost` and `ngpus=1`. It also refuses any existing
compute processes on the visible devices. Once exclusive node ownership is
confirmed, it selects one H100 UUID, requires exactly one CUDA-visible GPU,
and runs a tiny FP16 FlashAttention smoke test. Reports are saved in
`gpu-assignment.json` and `gpu.env`. An idle GPU by itself is never accepted as
proof of assignment. The model uses logical `cuda:0` inside the selected visibility.

On 2026-11-14 a shared-node single-GPU diagnostic on `hpc3-g05-n02` started
promptly but exposed a GPU already running a process in another PBS job's cgroup.
PBS advertised two GPUs; PCI enumeration, the driver and CUDA each saw only one.
No CUDA visibility variable was supplied. This is evidence of an inconsistent
scheduler/hardware view, not merely a CUDA index selection problem. The exact
administrator-side cause is unconfirmed; hook configuration and system kernel
logs are not readable by this user. Exclusive placement is the current workaround.
See [GPU_DIAGNOSIS.md](GPU_DIAGNOSIS.md) for evidence and limits.

To repeat read-only inspection under a short single-GPU allocation:

```bash
qsub experiments/textvqa200/gpu_diagnose.pbs
```

The deep diagnostic does not launch GPU kernels; CUDA only enumerates devices.
It writes `artifacts/gpu-probes/<JOBID>-deep.log`. `gpu_probe.pbs` provides a
smaller visibility report. Neither diagnostic starts the model. Only the pilot,
after its exclusive-ownership guard, runs CUDA kernels. CPU guard tests:

```bash
python3 experiments/textvqa200/test_gpu_guard.py
```

Each submission creates `artifacts/pilot200-<PBS_JOBID>/` with scripts, manifest,
source hash/diff, job log and five result directories. Each directory contains
answers, individual scores, timing/memory, token traces, summary and pip freeze.
Per-example JSONL is flushed incrementally; the equivalent JSON array and summary
are written only on completion. Existing output directories cannot be overwritten.

After all five runs finish, the job automatically executes:

```bash
python3 experiments/textvqa200/summarize.py artifacts/pilot200-JOBID
```

Replace `JOBID` with the complete PBS job ID when running manually. The summarizer
requires 200 aligned answers in every run and checks configuration consistency,
aggregate metrics, and pruning traces before writing `comparison.json`. It reports
paired per-question score improvements/ties/regressions against both controls.
The official TextVQA evaluator supplies all scores.

## Interpretation and next step

This is one question sample. The three random-pruning seeds measure selection
variability; they are not three independent samples of the dataset. A repeated
image means question scores are not entirely independent. Report descriptive
results before drawing statistical conclusions, and do not compare this sample's
accuracy directly with the original first-20 sample as an improvement over time.

The completed 1,000-answer suite used 7 minutes 20 seconds of PBS walltime,
including 133.54 seconds of measured inference. See RESULTS.md for the breakdown
and the revised cost projection before budgeting larger runs. An independent reproduction by
the second collaborator is still pending; a Git clone alone does not establish it.

After completion, preserve lightweight answers/metrics/provenance as done for
the first baseline, then decide whether to scale further or add spatial sampling.
Keep weights, images and environment directories out of Git. TextVQA prompts and
images follow the attribution and licensing documented in the download guide.
