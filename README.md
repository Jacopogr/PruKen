# PruKen

Advanced Computer Vision course project studying visual token pruning and the
information horizon in vision-language models.

## Official baseline

The official Information-Horizon implementation is vendored in
[`third_party/information-horizon/`](third_party/information-horizon/), pinned to
commit [`75909b2`](https://github.com/YahongWang1/Information-Horizon/commit/75909b2936a13d7214e83514f0bc0cb9cc91139e).

See [UPSTREAM.md](UPSTREAM.md) for the exact version, import details and license.
The upstream [README](third_party/information-horizon/README.md) contains the
original preparation and evaluation instructions.

## Working with the imported code

The original instructions assume the upstream directory is the working directory.
From the PruKen repository root, use:

```bash
cd third_party/information-horizon
```

Before running evaluations on the UniTN HPC cluster, configure the environment,
model and dataset locations. The upstream shell scripts contain absolute paths
that need to be adapted to the cluster. The first TextVQA GPU baseline is validated; see
[`RESULTS.md`](experiments/textvqa20/RESULTS.md).

The first milestone is complete: the full model and DivPrune + Random were run
on 20 TextVQA examples, recording outputs, runtime and memory usage.

## TextVQA smoke-test baseline

See [`experiments/textvqa20/README.md`](experiments/textvqa20/README.md) for the
20-example protocol, environment setup, PBS submission, provenance and runtime
checks. The sample IDs and original OCR prompts are recorded in
[`subset.json`](experiments/textvqa20/subset.json). Large assets and run artifacts
are kept locally under `artifacts/` (ignored by Git).

For step-by-step checkpoint and dataset downloads, see the
[Data download guide](experiments/textvqa20/DATA_DOWNLOAD.md).

The [versioned baseline evidence](experiments/textvqa20/results/2026-11-13/README.md)
includes all 80 answers, individual measurements and provenance; no model weights
or image files are included.

## TextVQA-200 pilot

The [200-question pilot](experiments/textvqa200/README.md) uses a fixed random
sample to compare the full model, DivPrune alone and DivPrune + Random with
three seeds. It has separate data and outputs from the verified 20-question
baseline. See the pilot guide for preparation, PBS submission and validation.

The [verified pilot results](experiments/textvqa200/RESULTS.md) are available:
1,000 answers across five runs on 200 questions, completed on 2026-11-15.
