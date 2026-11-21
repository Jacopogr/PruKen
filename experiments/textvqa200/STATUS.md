# Pilot status — completed and audited, 2026-11-15

**524559 completed successfully (PBS exit 0)** on g05-n01, from 00:17:28 to
00:24:49 CET on 2026-11-15. All five runs contain 200 answers; all 1,000 scores
were recomputed during the audit. GPU ownership and FlashAttention preflight
passed. See [RESULTS.md](RESULTS.md) for the measured comparison.

The following allocation history records the earlier diagnostic failures.

The original two-GPU exclusive job `523961.hpc3-head1.unitn.it` was cancelled
while queued, at the user's request to relax the allocation. It did not execute
the pilot.

Its replacement, `524306.hpc3-head1.unitn.it`, requested **one H100**, 4 CPUs,
64 GiB host RAM and one hour, without a host constraint or exclusive placement.
PBS started it promptly on `hpc3-g05-n02`, but the GPU guard refused to proceed:

- No `CUDA_VISIBLE_DEVICES` or PBS GPU-file assignment was supplied.
- nvidia-smi exposed one H100 NVL (95,830 MiB).
- An existing Julia compute process (PID 3072093) was already active on that GPU.
- The guard recorded `status: refused` and exited before importing CUDA or
  launching FlashAttention or model inference. PBS exit status: **1**.

Earlier diagnostic `524245` additionally saw only `/dev/nvidia0`, accessible to
its allocation. PBS reported two available GPUs and one assigned GPU on the node
before the diagnostic. The discrepancy does not establish exclusive ownership
or correct per-device isolation. Diagnostic `524257` reproduced the guard refusal.
The first two diagnostics (`524228`, `524233`) failed on a driver query field
(`minor_number`) unsupported by this driver; the corrected probe no longer uses it.

## Replacement after deeper diagnosis

Job **524559.hpc3-head1.unitn.it** has now been submitted with one H100, no fixed
host, and **exclusive node placement**. It ran on g05-n01 with verified exclusive ownership, avoiding concurrent
GPU use by other jobs. Exclusive placement reserved otherwise idle node resources.
Measured results are now available in RESULTS.md.

Deep diagnostic `524520` found one PCI NVIDIA device, one driver device and one
CUDA device on g05-n02, while PBS advertised two. The existing compute process
was in PBS cgroup `522501.1`, distinct from the diagnostic's `524520.1` cgroup.
Administrative hook data and system kernel logs were inaccessible. See
[GPU_DIAGNOSIS.md](GPU_DIAGNOSIS.md). The workaround does not repair the cluster
configuration; that still requires HPC administrators.

The revised guard requires exclusive ownership in PBS, checks for existing
compute processes, selects one H100 UUID, and only then tests CUDA/FlashAttention.
Five CPU decision tests pass. The revised guard passed on the assigned H100 and all five pilot runs completed.

Prepared and verified:

- Fixed-seed sample: 200 distinct questions, 199 images, no overlap with the
  original 20 question IDs; prompts copied verbatim.
- Source/image hashes checked; preparation reproduces the same manifest.
- CPU preflight: every marker at offset 35 and all prompts match official scoring
  annotations. Expanded full-model input lengths: 642–899 tokens.
- Python/shell syntax and whitespace checks; original baseline checksums pass.
- New control configuration: DivPrune retains 284 patches throughout; the three
  two-stage seeds retain 284 then 38 at layer 20. GPU layer-length and index checks passed for every example.

Inspect the completed replacement:

```bash
qstat -fx 524559.hpc3-head1.unitn.it
# GPU ownership evidence:
cat artifacts/pilot200-524559.hpc3-head1.unitn.it/gpu-assignment.json
```

Full original reports and logs are local under `artifacts/gpu-probes/` and
`artifacts/pilot200-524306.hpc3-head1.unitn.it/`. They are ignored by Git.
See [HPC_SUPPORT.md](HPC_SUPPORT.md) for a message the project owner can send to
HPC support. No message has been sent by the assistant.
