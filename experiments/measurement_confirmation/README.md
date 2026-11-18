# Fresh-image measurement confirmation

Read [PROTOCOL.md](PROTOCOL.md) for the frozen hypothesis, population, metrics,
single primary contrast, numerical controls and scheduling fallback. This follows
the [40-image calibration](../measurement_validity/RESULTS.md).
The 200-image confirmation completed successfully in job 538449; see
[RESULTS.md](RESULTS.md) for the prespecified primary comparison and limitations.
Post-confirmation [component ablations](ABLATIONS.md) reuse saved probabilities.
The [numerical robustness protocol](ROBUSTNESS_PROTOCOL.md) freezes a random
20-image check plus 13 separate diagnostic cases, with FP16/FP32 greedy outputs.

Prepared inputs contain 500 fresh, distinct images, with a nested 200-image fallback.
All 214 images used by the prior baseline/exploratory studies are excluded; five
additional images have an empty canonical normalized answer and no first target
token, and are listed as data-only exclusions. Sampling is from 2,947 eligible
images, with one question per image and seed 2026111702. The 500-image sample has
99 initial-boundary targets; the 200-image fallback has 39. No stratum balancing.

All data were already available in the local dataset archive. Selected images
are extracted under ignored `artifacts/measurement-confirmation/images/`.
Annotation-derived variants average 5.748 per image in the 500-image sample
(maximum 27). Original licenses and imported upstream source are retained.

## Execution

```bash
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
.venv/bin/python experiments/measurement_confirmation/prepare.py
python3 experiments/measurement_confirmation/test_variants.py
qsub experiments/measurement_confirmation/probe.pbs

# After all three probe audits have passed:
.venv/bin/python experiments/measurement_confirmation/check_probe.py \
  artifacts/measurement-confirmation-probe-PROBE_JOB_ID \
  --count 200 --output artifacts/confirmation-readiness200.json
.venv/bin/python experiments/measurement_confirmation/check_probe.py \
  artifacts/measurement-confirmation-probe-PROBE_JOB_ID \
  --count 500 --output artifacts/confirmation-readiness500.json

# Try the longer job only if immediate scheduling is possible.
qsub -v CONFIRMATION_PROBE_RUN=artifacts/measurement-confirmation-probe-PROBE_JOB_ID \
  experiments/measurement_confirmation/main500.pbs

# If the 500-image job remains queued, cancel THAT job before submitting this:
qsub -v CONFIRMATION_PROBE_RUN=artifacts/measurement-confirmation-probe-PROBE_JOB_ID \
  experiments/measurement_confirmation/main200.pbs
```

Do not submit both main jobs together. `commonGPUQ` allows long jobs, while the
observed `shortGPUQ` limit is 7h59. Both requests require an exclusive H100 node
and use one GPU, without a fixed hostname. The old 9.76-hour estimate does not
include the new answer-variant passes. Readiness uses measured probe costs and
40% headroom plus 10 minutes. Requested ceilings: 20h for 500 and 7h55 for 200;
these are maximum allocations, not expected runtimes. If the timing gate fails,
do not submit main inference without explicitly revising the allocation/scope.

The new experiment uses optional manifest/variant support in the existing
measurement runner and verifier, and an optional confirmation selector in
`semantic_groups/build_manifest.py`. Defaults preserve old experiments.
All GPU operations, including selection, run inside PBS allocations. Source,
input, environment, model revisions, selection scores, GPU assignment and progress
are saved per run. Main data are audited and the prespecified primary comparison
is computed automatically after successful completion.

## Monitoring and outputs

```bash
qstat -f JOB_ID                 # running/queued state
qstat -fx JOB_ID                # final status and walltime
cat artifacts/measurement-confirmation-200-JOB_ID/results/progress.json
```

Use the exact server-qualified job ID in artifact paths. A run includes
`manifest.json`, `results/conditions.jsonl`, `results/validations.json`,
`results/audit.json`, `analysis.json` and `oracle_selections.jsonl` when complete.
An R state means PBS started execution; `progress.json` confirms measured
conditions are being produced. Logging out does not cancel a batch job.

For CPU re-analysis:

```bash
.venv/bin/python experiments/measurement_validity/verify.py \
  --manifest RUN_DIRECTORY/manifest.json RUN_DIRECTORY/results
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python \
  experiments/measurement_confirmation/analyze.py RUN_DIRECTORY
```

All primary metrics select among the same six quartets, and the utility of the
selected group is its generated official TextVQA score. Selection using reference
answers is a diagnostic oracle, not an inference-time pruning proposal. Per-image
bootstrap uncertainty is required; secondary metrics/depths are exploratory.
