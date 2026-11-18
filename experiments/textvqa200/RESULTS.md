# TextVQA-200 pilot results — 2026-11-15

PBS job `524559.hpc3-head1.unitn.it` completed successfully with exit status **0**
on `hpc3-g05-n01.unitn.it`. It started at **00:17:28 CET** and ended at
**00:24:49 CET** on 2026-11-15; PBS reports **7 minutes 20 seconds** walltime.
All five runs completed, producing **1,000 answers** on the same 200 questions.
Original artifacts: `artifacts/pilot200-524559.hpc3-head1.unitn.it/` from the
repository root (local, Git-ignored).
The [versioned results archive](results/2026-11-15/README.md) contains the
answers, per-example measurements and evidence needed to check the comparison.

## GPU allocation and environment

The revised allocation requested one H100, 4 CPUs, 64 GiB host RAM and exclusive
node placement, without specifying a hostname. The guard queried the running
job's PBS resources, confirmed exclusivity and found no existing GPU compute
processes. The node exposed two H100 NVL GPUs; the guard selected exactly one
by UUID (`GPU-6dfee6b0-6dc3-fab9-4ae8-19621bba1b99`). CUDA exposed one selected
device and the FP16 FlashAttention smoke test passed before model loading.

Environment: Python 3.11.3, PyTorch 2.1.2+cu121, Transformers 4.37.2,
torchvision 0.16.2, FlashAttention 2.5.9.post1, CUDA runtime/toolkit 12.1,
NVIDIA driver 580.105.08. H100 NVL device memory: 95,830 MiB reported by
nvidia-smi. LLaVA-1.5-7B and CLIP revisions match the initial baseline.
FP16 without quantization, batch 1, greedy decoding, one beam, max 128 tokens;
original OCR prompts and `vicuna_v1` preserved.

This validates the exclusive-node workaround on this host. The shared-node
inventory/assignment discrepancy observed on g05-n02 remains unresolved. Exclusive
placement reserves the whole two-GPU node even though PBS accounts for one
requested GPU and the model uses one. Walltime corresponds to about 0.122
requested GPU-hours, or 0.244 physical GPU-hours made unavailable by reserving
the two-GPU node; neither is a monetary billing estimate.

## Accuracy, time and memory

The fixed-seed sample (`20261114`) contains 200 distinct questions and 199 images,
uniformly sampled from 5,000 validation prompts. There is no overlap with the
first-20 question IDs. Accuracy uses the vendored official TextVQA evaluator,
including its answer normalization and soft agreement score.

| Method | Seed | Accuracy | Delta vs full (pp) | Mean inference (ms/question) | Peak allocated (GiB) |
|---|---:|---:|---:|---:|---:|
| Full, 576 patches | 0 | 56.10% | — | 134.34 | 14.245 |
| DivPrune, 284 throughout | 0 | 53.25% | -2.85 | 131.50 | 13.927 |
| DivPrune + Random, 284 → 38 | 0 | 51.25% | -4.85 | 134.48 | 13.811 |
| DivPrune + Random, 284 → 38 | 1 | 50.60% | -5.50 | 134.48 | 13.811 |
| DivPrune + Random, 284 → 38 | 2 | 52.40% | -3.70 | 132.89 | 13.811 |

Mean accuracy over random-pruning seeds: **51.42%**, range **50.60–52.40%**.
The extra random stage decreases accuracy by 0.85–2.65 percentage points relative
to the same DivPrune first stage (mean decrease 1.83 pp). The first stage alone
loses 2.85 pp relative to full inference on this sample.

| Run | Loading (s) | Inference, 200 questions (s) | Preprocessing/H2D total (s) |
|---|---:|---:|---:|
| Full | 63.764 | 26.868 | 5.230 |
| DivPrune | 2.540 | 26.301 | 4.467 |
| DivPrune + Random, seed 0 | 2.547 | 26.895 | 4.578 |
| DivPrune + Random, seed 1 | 2.596 | 26.896 | 4.507 |
| DivPrune + Random, seed 2 | 2.513 | 26.579 | 4.270 |

One complete warm-up per process is excluded from reported inference time and
allocator peak resets. Inference includes the vision encoder, pruning, prefill,
decoding and audit hooks, measured with CUDA synchronization. Resident model
weights are included in allocated peaks. Reserved peaks and loading peaks are
retained in raw outputs. These are PyTorch allocator measurements, not complete
process VRAM or host RAM measurements.

DivPrune lowers mean latency by about 2.1%; two-stage pruning differs from full
by roughly -0.1% to +1.1% latency reduction. These small differences in one short
run do not establish a meaningful speedup. Output lengths also differ across
methods. Peak allocated memory decreases by about 0.32 GiB for DivPrune and
0.43 GiB for two-stage pruning (2.2% and 3.0% of the full peak).

Loading order and filesystem cache are confounded: the full model loaded first
and took much longer. This must not be interpreted as a pruning loading benefit.
The sum of reported loading, inference and preprocessing does not equal PBS
walltime: imports, preflight, warm-ups, scoring, instrumentation and file writes
are additional. Batch 1 and the Python audit code limit efficiency conclusions.

## Paired comparison

Counts compare individual official soft scores, not just correct/incorrect labels.

| Comparison | Better | Worse | Equal | Mean score delta (pp) |
|---|---:|---:|---:|---:|
| DivPrune vs full | 6 | 10 | 184 | -2.85 |
| Random seed 0 vs DivPrune | 1 | 5 | 194 | -2.00 |
| Random seed 1 vs DivPrune | 1 | 7 | 192 | -2.65 |
| Random seed 2 vs DivPrune | 4 | 5 | 191 | -0.85 |

For question 35047 the full model answered `TEMPER`, DivPrune answered `Temper`
(both score 1.0), and random seed 0 answered `Big brother` (score 0.0). For
question 35526 the full/DivPrune answers normalize to `8z62131` (score 1.0), while
random seed 0 answered `X6839812` (score 0.0). These are concrete cases for later
visual inspection; no causal claim about particular patches is established.

## Verification

The post-run audit recomputed all 1,000 individual scores and all five aggregate
scores from answers and official local annotations with the vendored evaluator.
It also reran the comparison checks and verified:

- 200 aligned answers per run, identical question IDs, images and OCR prompts;
- subset/manifest consistency and all 200 image hashes;
- per-example JSONL matches the final JSON array;
- all 32 prefill layer lengths match 576, 284, or 284 → 38 as configured;
- visual offset 35 and retained index counts, uniqueness and bounds;
- identical first-stage DivPrune indices for the control and three random seeds;
- second-stage survivor-to-original-patch index mapping;
- consistent precision, versions, model revisions, generation settings and subset;
- aggregate score, timing and allocated-memory peaks consistent with raw records.

No GPU inference was rerun for this audit. The original 20-question baseline
remains unchanged. Raw audit output is `verification.txt` in the local run folder.

## Interpretation and next experiment

On this sample the full model has the highest accuracy, and the random second
stage introduces a further loss after DivPrune. This differs from the ordering
on the first-20 smoke test, which used a different, much smaller sample. Neither
sample alone warrants general claims about the paper or all TextVQA questions.
The three seeds measure random-selection variability, not independent dataset
replication; 199 images underlie 200 question records. No significance claim is
made. DivPrune-only and two-stage methods also have different compute budgets.

The next useful extension is a spatially balanced second stage with the same
first-stage survivor set, layer 20 and 38-token budget, on this exact sample and
matched seeds. Before scaling, inspect errors and verify the collaborator's
independent reproduction. A performance claim would additionally need repeated
benchmarking with controlled output lengths and minimized audit overhead.

Linear planning estimate from this pilot: for 5,000 questions, the full model
needs about 11.20 minutes of inference; DivPrune about 10.96 minutes; each
random seed about 11.07–11.21 minutes. All five runs together require about
55.64 minutes of inference and 9.60 minutes of preprocessing/H2D, approximately
65.25 minutes before loading and other overhead. A larger PBS run needs more
than the current one-hour limit; a two-hour initial request would provide
headroom but remains an estimate. Setup/downloads and queue time are excluded.
The short-answer distributions and instrumentation may change with sample size.

## Inspect locally

```bash
qstat -fx 524559.hpc3-head1.unitn.it
cat artifacts/pilot200-524559.hpc3-head1.unitn.it/comparison.json
python3 experiments/textvqa200/summarize.py artifacts/pilot200-524559.hpc3-head1.unitn.it
```

The complete cluster logs are stored with the original run under `artifacts/`.
