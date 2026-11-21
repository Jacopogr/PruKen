# Single-GPU assignment question for HPC support

Suggested message for the project owner to send; not sent automatically.

Subject: PBS single-H100 job sees a GPU already running another compute process

Hello,

We are preparing a small LLaVA inference experiment on the UniTN HPC cluster.
On 2026-11-14 we submitted a job to `shortGPUQ` with:

```text
select=1:ncpus=4:mem=64gb:ngpus=1:gpu_type=H100
walltime=01:00:00
```

There was no host constraint or exclusive placement. Job
`524306.hpc3-head1.unitn.it` started on `hpc3-g05-n02` around 18:02 local time.
The job did not receive CUDA_VISIBLE_DEVICES or PBS_GPUFILE. nvidia-smi showed
one H100 NVL, UUID `GPU-f7c098ef-e6e4-8f05-2dd1-dcdabdf7efcf`, with an existing
Julia compute process (PID 3072093). Earlier diagnostic `524245` saw only
`/dev/nvidia0`, which it could open. PBS reported `resources_available.ngpus=2`
on the node and one GPU assigned before these single-GPU jobs were submitted.

Our preflight stopped before any CUDA kernels or model inference to avoid
interfering with the existing process. Could you clarify:

1. How should a job discover and select its PBS-assigned GPU on this cluster?
   Is device isolation enforced by cgroups, or is there a wrapper/environment
   variable that we should use?
2. Is GPU sharing expected for `ngpus=1` in this queue, or should the assigned
   GPU be exclusive to that allocation?
3. Is the configured GPU count of two on `hpc3-g05-n02` consistent with its
   current hardware/visibility, and is the cgroup configuration healthy?

We can provide the full job log and diagnostic report if useful. We would like
to request a single H100 without reserving a whole node.

Thank you.

Additional diagnostic evidence: job `524520` on the same node reported only one
NVIDIA GH100 PCI device (`89:00.0`), one driver GPU directory and one CUDA device.
The existing GPU process was in `/pbs_jobs.service/jobs/522501.1/1`, while our
process was in `/pbs_jobs.service/jobs/524520.1/1`. This confirms distinct PBS
jobs were able to see the same active device. We have switched the pilot to
exclusive node placement as a workaround while requesting one H100 and no fixed
host; we still need clarification/correction for shared-node GPU allocations.
