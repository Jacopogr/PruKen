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
that need to be adapted to the cluster. GPU inference has not yet been validated
for this project.

The next milestone is to run the original model and one pruning baseline on a
small set of examples, recording outputs, runtime and memory usage.
