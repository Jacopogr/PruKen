# GPU assignment diagnosis — 2026-11-14

The single-GPU rejection was not caused by the model or its memory requirement.
Evidence collected inside PBS job `524520` on `hpc3-g05-n02`:

| Check | Observation |
|---|---|
| PBS configured inventory | `resources_available.ngpus = 2` |
| PCI inventory (`lspci -nn`) | One NVIDIA GH100 device, `89:00.0`, ID `10de:2321` |
| NVIDIA driver inventory | Only `/proc/driver/nvidia/gpus/0000:89:00.0` |
| GPU device nodes | Only `/dev/nvidia0` (plus control/UVM nodes) |
| CUDA enumeration | One visible GPU |
| Existing process | PID 3072093, PBS cgroup `/pbs_jobs.service/jobs/522501.1/1` |
| Our diagnostic | PBS cgroup `/pbs_jobs.service/jobs/524520.1/1` |
| CUDA visibility assignment | No variable provided |
| Driver | 580.105.08, H100 NVL, UUID `GPU-f7c098ef-e6e4-8f05-2dd1-dcdabdf7efcf` |

The GPU process belongs to a different PBS job. The resource count exposed by
PBS differs from the hardware/driver view in our allocation. An administrator
must determine whether the count is stale, a device is missing, or additional
visibility/isolation configuration is involved. We cannot conclusively identify
the underlying administrative cause: access to hook data, mom hooks and system
kernel logs was denied. No permissions were bypassed and no system configuration
or other user's process was modified. Original diagnostic output is in
`artifacts/gpu-probes/524520.hpc3-head1.unitn.it-deep.log`.

## Implemented workaround

The pilot requests `ngpus=1:gpu_type=H100`, no fixed host, and `place=excl`.
Exclusive node ownership is verified by querying the running job's actual PBS
resource list. After confirming ownership and no existing GPU compute processes,
the guard selects one H100 by UUID, verifies one CUDA device and tests FP16
FlashAttention before the model loads. Multiple physically visible GPUs are
acceptable under verified exclusive ownership; only the selected device is used.

This is less restrictive than the original two-GPU/fixed-host request, but still
reserves the whole node. It is an operational workaround, not a fix to the PBS
inventory or a verification of safe GPU sharing. The replacement `524559` completed on g05-n01 on 2026-11-15 with exit 0.
Its guard verified exclusive ownership, an empty initial GPU process list and
a successful CUDA/FlashAttention test; all five model runs finished. See
[RESULTS.md](RESULTS.md). This validates the workaround on g05-n01 without
resolving the g05-n02 shared-node discrepancy.

Five CPU tests verify rejection of a shared allocation even if idle, rejection
of existing GPU processes, rejection of wrong GPU count/type, and selection of
one H100 under exclusive ownership. These tests do not emulate hardware isolation.

## Administrative resolution

The support message in [HPC_SUPPORT.md](HPC_SUPPORT.md) should include diagnostic
524520 and ask administrators to reconcile `ngpus=2` with the PCI/driver inventory
and verify device isolation on the node. Only administrators can repair that
configuration. No support message has been sent automatically.

Relevant primary documentation:

- [PBS Professional Administrator's Guide](https://help.altair.com/2024.1.0/PBS%20Professional/PBSAdminGuide2024.1.pdf): GPU discovery and isolation depend on site hooks/configuration.
- [NVIDIA CUDA environment variables](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/environment-variables.html): `CUDA_VISIBLE_DEVICES` restricts application visibility; it does not allocate resources in PBS.
