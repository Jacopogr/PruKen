# Contextual removal pilot

This experiment moves from retaining isolated coalitions to deleting coalitions
from realistic visual token budgets. It uses the 20 previously explored images
in the joint-contribution pilot. The [protocol](PROTOCOL.md) defines the
interventions, candidate comparisons and interpretation.

The vendored DivPrune routine selects nested contexts of 72 and 144 visual
tokens. The same six quartets per image are drawn before scoring and reused at
both budgets and both intervention boundaries. Removing a whole quartet leaves
68 or 140 tokens. The main pilot has 8,320 conditions and 68,640 variant
evaluations. Its lead comparison is the generated TextVQA score after deleting
the group selected by standalone first-token utility versus weighted answer
mass, using the 144-token context at boundary 20. Uniform deletion is evaluated
by averaging the same six candidate outcomes.

The completed V100 run and downloadable analysis files are documented in the
[pilot results](RESULTS.md).

## Running on the cluster

```bash
qsub experiments/contextual_removal/run.pbs
qstat -fx JOB_ID
```

The default allocation requests one H100 on a shared node with a four-hour
limit. The GPU check verifies the device indicated by the scheduler or
confirmed by device isolation, and checks for an existing compute process
on it before loading the model.

A V100 fallback uses a shared node whose PBS inventory and driver inventory
both show just one GPU. The job must own that GPU slot. Run it with eager
attention in FP16 across the entire pilot:

```bash
qsub -v CONTEXT_GPU_TYPE=V100 \
  -l select=1:ncpus=4:mem=64gb:ngpus=1:gpu_type=V100 \
  -l walltime=06:30:00 experiments/contextual_removal/run.pbs
```

The V100 uses Volta, which lies outside FlashAttention 2's supported
architectures. See the [NVIDIA CUDA capability table](https://developer.nvidia.com/cuda/gpus/legacy)
and the [FlashAttention requirements](https://github.com/Dao-AILab/flash-attention/tree/v2.5.9.post1#installation-and-features).
The local PyTorch CUDA build contains kernels for SM 7.0. The two-image check
validates execution and memory on the actual device. The job derives its
runtime budget from the probe and the live PBS walltime after allocation.
Record the V100/eager configuration when interpreting scores or comparing
with previous H100/FlashAttention runs.
The job prepares the DivPrune contexts, runs a two-image technical check and
applies the measured runtime gate before the main sweep. It then audits every
condition and generates the CPU comparisons.

The job writes its files under `artifacts/contextual-removal-JOB_ID/`, where
`JOB_ID` includes the server suffix. The selection and its provenance are in
`manifest.json` and `divprune-source.sha256`. Check `job.log` for the active
stage, `probe/progress.json` or `results/progress.json` for completed work, and
`readiness.json` for the measured cost estimate. The main analysis writes
`analysis.json`, `groups.json` and `decisions.json`. Each profile saves
condition-level probabilities, decoded answers, timing and an audit.

## Submission on 18 November 2026

Job **550028.hpc3-head1.unitn.it** was submitted to `shortGPUQ`. At initial
verification it was queued with exclusive placement. The placement was changed
in place with `qalter -l place=shared 550028.hpc3-head1.unitn.it`.
PBS started it at 11:35:23 CET on `hpc3-g05-n02`. The guard found an unset
`CUDA_VISIBLE_DEVICES` and one visible H100 with a running compute process.
The job exited 1 at the GPU check before loading the model. The technical
probe and main analysis still need a usable allocation.
The allocation report is saved in
`artifacts/contextual-removal-550028.hpc3-head1.unitn.it/gpu-assignment.json`.
Local validation covered exact subset enumeration, image checksums,
previous-runner compatibility, analysis serialization and shared allocation
checks for an explicit device, a conflicting process and a missing mask.

Shared H100 retry **550401.hpc3-head1.unitn.it** started on `hpc3-g05-n01`
at 11:44:16 CET. The driver exposed two H100s and the job could open both
devices in its PBS cgroup. PBS supplied no `CUDA_VISIBLE_DEVICES`. The job
exited 1 before model loading because the assigned GPU was ambiguous.

Shared V100 retry **550415.hpc3-head1.unitn.it** started on `hpc3-g04-n02`
at 11:48:00 CET. It uses the fallback command above and the same intervention
and comparison design. The new hardware and attention backend are explicit
in its run configuration. PBS and the driver both showed one GPU, a Tesla
V100 PCIe with 16 GiB. The single-device assignment and CUDA checks passed.
The last verified stage was checkpoint loading, before the two-image probe.
