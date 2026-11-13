# Verified baseline — 2026-11-13

PBS job `514037.hpc3-head1.unitn.it` completed with exit status 0 on
`hpc3-g06-n01.unitn.it`. All 80 answers and measured results are available in the
[versioned evidence bundle](results/2026-11-13/README.md). Original artifacts remain
in `artifacts/run-514037.hpc3-head1.unitn.it/`. Git was initially clean at execution;
no commit or push was performed during the experiment.

## Environment

- NVIDIA H100 NVL, 95,830 MiB reported by nvidia-smi, driver 595.71.05.
- Python 3.11.3; PyTorch 2.1.2+cu121; Transformers 4.37.2;
  torchvision 0.16.2; FlashAttention 2.5.9.post1 (official cu122/Torch2.1 ABI
  wheel, successfully used with the installed CUDA 12.1 runtime).
- Toolkit CUDA 12.1.105. The CUDA 13.2 label in nvidia-smi is driver capability,
  not the runtime used by PyTorch.
- FP16, no quantization, one active GPU, batch 1, greedy decoding, max 128 tokens.
- PBS reserved the two-GPU node exclusively because diagnostic device visibility
  did not identify the assigned GPU. Four CPUs and 64 GiB host RAM requested.
- PBS walltime: 152 seconds, equivalent to 0.0844 reserved GPU-hours (two GPUs).
- Full resolved environment is in `requirements.lock.txt` and per-run pip freeze.

## Observations

| Method | Seed | TextVQA accuracy | Loading (s) | Inference total, 20 (s) | Mean/example (ms) | Peak allocated (GiB) |
|---|---:|---:|---:|---:|---:|---:|
| Full | 0 | 41.0% | 81.710 | 2.561 | 128.07 | 14.181 |
| DivPrune + Random | 0 | 51.5% | 2.754 | 2.490 | 124.48 | 13.756 |
| DivPrune + Random | 1 | 46.5% | 2.570 | 2.490 | 124.52 | 13.756 |
| DivPrune + Random | 2 | 46.5% | 2.554 | 2.463 | 123.13 | 13.756 |

Pruning accuracy mean across seeds: 48.17%; range 46.5–51.5%.
This is a deterministic first-20 smoke test, not a representative accuracy
comparison or evidence of general superiority. Timing differences are small;
no speedup claim is warranted from this single short measurement.

Warm-up is excluded. Inference includes vision encoding, pruning, prefill and
cached decoding, with CUDA synchronization at measurement boundaries. CPU image
preprocessing and H2D transfer are measured separately: mean 41.71 ms full,
26.02 / 21.69 / 25.69 ms pruning. Loading excludes Python imports. The first
model load was much slower than later loads, consistent with filesystem cache
warming; this is not a pruning speedup. Memory is PyTorch allocator peak including
weights, not the full process VRAM footprint. Peak reserved memory, loading peak,
individual scores and output token counts are retained in raw JSON.

## Checks passed

- Identical IDs and verbatim OCR prompts for all four runs; 20 results each.
- Actual tokenized image marker at offset 35 on every example; 576 CLIP patches.
- Full model: all 32 decoder layers retain all 576 visual tokens.
- Official pruning configuration: 284 tokens entering layers 0–19, 38 entering
  layers 20–31. Counts verified through actual prefill tensor lengths.
- Kept indices recorded for each stage; uniqueness and bounds verified.
- Every model parameter on CUDA; no CPU offload; eval mode; FP16.
- Official TextVQA evaluator prints the same aggregate scores as per-example
  scoring. Mapping uses image ID plus normalized question; native question IDs
  are also retained in the manifest and per-example records.
- `pip check`, module imports, Python syntax, shell syntax and `git diff --check`
  passed. The real runs exercised the previously broken no-pruning path.

## Cost projection

For 5,000 examples with similar prompt/output lengths:

- Full: about 10.67 minutes inference, plus 3.48 minutes preprocessing.
- Each pruning seed: about 10.26–10.38 minutes inference, plus 1.81–2.17 minutes
  preprocessing.
- Full + three seeds: 41.68 minutes inference; approximately 51.27 minutes with
  measured preprocessing. Allow roughly 54 minutes including loading and process
  startup under conditions resembling this run, excluding queue/setup/downloads.
- At the current exclusive allocation this is about 1.8 reserved GPU-hours;
  actual single-device runtime is about 0.9 hours. A verified single-GPU allocation
  would avoid the idle second GPU reservation. No monetary tariff was supplied.

These are linear extrapolations from only 20 examples with short answers (full
model output tensors contain 3–8 tokens). More varied or longer answers can
increase runtime substantially. Re-measure on a larger pilot before budgeting
full-scale experiments. For a 5,000-example suite, increase the one-hour PBS limit
with appropriate headroom (the queue maximum observed is 07:59:00).

## Re-run

```bash
qsub experiments/textvqa20/baseline.pbs
# Once finished, substitute the complete new PBS job ID:
python3 experiments/textvqa20/summarize.py artifacts/run-JOBID --examples 5000
```

Preparation and source URLs are in `README.md` in this directory. Run folders
are unique, and the runner refuses to overwrite existing output folders.

## Issues resolved / remaining limitations

The first diagnostic job (`513945`, H100 node g05-n01) repeatedly failed before
script execution, PBS exit -10. It was stopped; the second diagnostic (`513964`,
g06-n01) succeeded. No cause is asserted without administrator logs. The baseline
was completed on the verified node, and there are no remaining execution blockers.

Only upstream source change: initialize `K=None` for unpruned inference. Offsets
are preserved and verified rather than silently changed. Training/UI dependencies
from the large upstream environment are omitted; this environment is for inference.

The lightweight evidence bundle is versioned. Complete original artifacts remain
local and Git-ignored: keep `artifacts/run-514037.hpc3-head1.unitn.it/`,
`artifacts/models.json`, source datasets and logs to reproduce and audit results.
