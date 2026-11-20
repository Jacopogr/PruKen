# Window-group pilot: results of the 2026-11-20 run

Validation probe PBS job `558724.hpc3-head1.unitn.it`, then main run PBS job
`558795.hpc3-head1.unitn.it` (one shard, 1020 records = 204 examples × layers
0, 1, 2, 4, 8). Both ran on an exclusive NVIDIA H100 NVL with flash-attention 2
in FP16. The analysis ran as a CPU job (`analyze.pbs`).
Code: commit `2feffc8`. The uncommitted change in `source.patch` (`place=excl`
in the PBS files) is committed in `98397a3`. The sources frozen in the run directory
are identical to `experiments/window_groups` at that commit (`source-hashes.txt`).

| Item | Value |
| --- | --- |
| Probe checks passed | 1575 / 1575 (batched vs engine 735, batch invariance 735, engine vs hooks 30, upstream paper path 75) |
| Probe: context alone has `p_first` > 0.9 | 0 / 15 |
| Records / groups / summary cells | 1020 / 165 240 / 2700, complete, nothing skipped |
| Main run duration | 40 min 45 s (11:22:17 to 12:03:02, including model load); walltime requested 01:07:00 from the probe budget |

## Headline (`p_first`, start = high-gain window)

Primary comparison (group vs no visual token). Groups are **sub-additive**: the
joint gain stays close to the best single window, while the sum of single gains grows
with size. At layer 0, size 8: joint 0.36–0.39 vs a sum of singles of 0.91–0.92 for
spatial and pertinence groups (excess ≈ −0.53, CI excludes 0). Spatial groups are the
most redundant at every layer. At size 8 their excess is 0.23–0.42 below the
random-group excess (`excess_vs_random`, layers 0–8). Random groups are also sub-additive, but less so
(−0.04 to −0.12 at size 8).

Secondary comparison (context + group vs context, context = top 4 windows): the
gains are an order of magnitude smaller and the excess is ≈ 0, with CIs that include
0 in almost every cell.

These are the means. See `main/analysis/summary.csv` for every layer × comparison ×
start × criterion × size × readout cell, with bootstrap 95% intervals.

## Contents

- `main/`: the main run.
  - `launch.json`, `git-head.txt`, `source.patch`, `source-hashes.txt`: provenance.
  - `shard-0/records.jsonl.gz`: all raw records, gzip-compressed (23 MB, 106 MB
    uncompressed). Their format is in the [experiment guide](../../README.md#record-format-recordsjsonl).
  - `shard-0/config.json`, `complete.json`, `job.log`, `gpu-assignment-*.json`: run
    configuration, completion marker, log and GPU isolation check.
  - `analysis/summary.csv`, `summary.json`, `completeness.json`: aggregate tables.
    `analysis.log` is the analysis job log.
- `probe/`: the validation probe. `probe/summary.json` (checks and budget),
  `checks.json` (every check with its error), `margins.json` (void/full/context
  `p_first` per probed example-layer), `budget.json`, `config.json`, plus
  `environment.txt` (pip freeze, shared with the main run), `job.log`,
  `gpu-assignment.json`, `git-head.txt`, `source.patch`, `source-hashes.txt`.

Not included:
- `analysis/group_metrics.csv` (153 MB, one row per group × readout). Regenerate it
  from the records on any machine with Python and numpy; it takes about 1 min and
  1.2 GB RAM, and the bootstrap is seeded, so the output is deterministic:

  ```bash
  mkdir -p /tmp/wg/shard-0
  gunzip -c experiments/window_groups/results/2026-11-20/main/shard-0/records.jsonl.gz > /tmp/wg/shard-0/records.jsonl
  python3 experiments/window_groups/analyze.py /tmp/wg --manifest experiments/window_groups/manifest.json --output /tmp/wg/analysis
  ```

- The probe's raw records and smoke run, and the first probe attempt `555476`. That
  attempt stopped in `gpu_guard.py` because a shared allocation could not be isolated
  to one GPU, which led to `place=excl`.

Absolute paths in the configs and logs were made repository-relative. Check the archive
from the repository root:

```bash
(cd experiments/window_groups/results/2026-11-20 && sha256sum --check SHA256SUMS)
```
