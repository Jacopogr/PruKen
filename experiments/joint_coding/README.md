# All-subset joint-contribution pilot

See [PROTOCOL.md](PROTOCOL.md) for frozen sampling, response scales, functional
contrasts, practical answer events and limitations. This returns to the original
joint-coding motivation after the completed measurement study.
The completed pilot produced eight decoded-complementarity groups on four
images. The [minimal-subset case follow-up](case_followup/README.md) analyses
their pairs/triples and freezes a matched FP16/FP32 check on every candidate.

Twenty previously explored images are selected by IDs only, seed 2026111706.
They have two initial-boundary references and 18 other references. This is a
small calibration sample; no absence-of-effect or population-frequency claim is
supported by its composition. All existing six quartet candidates per image
are reused at boundaries 0/8/16/24/28. The new measurements include variants on
singletons, pairs and triples, which were absent from the prior variant study.

| Stage | Images | Conditions | Variant passes |
|---|---:|---:|---:|
| Technical probe, boundaries 0/24 | 2 old probe images | 340 | 512 |
| Main FP16 FlashAttention pilot, five boundaries | 20 | 8,790 | 72,625 |
| Each FP16 eager / FP32 eager control, boundaries 0/24 | 4 prespecified images | 704 | 6,522 |

No candidate or threshold is selected from the new outcomes. The primary
response scale is weighted EOS-terminated answer-set probability, with original
first-token, unweighted, canonical-case and log-scale counterparts exported.
Excess over singleton gains (E), pure four-way term (H4), and actual generated
answer improvements answer different questions; see the protocol before making
a joint-coding claim. Numerical controls test four images and do not bound all
effects or certify untested events.

## Reproduction

```bash
python3 experiments/joint_coding/prepare.py
python3 experiments/joint_coding/test_effects.py
qsub experiments/joint_coding/probe.pbs

# Only after the all-subset probe has completed and its CPU audit passed:
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
.venv/bin/python experiments/joint_coding/check_probe.py \
  artifacts/joint-coding-probe-PROBE_JOB_ID \
  --output experiments/joint_coding/readiness.json
qsub -v JOINT_PROBE_RUN=artifacts/joint-coding-probe-PROBE_JOB_ID \
  experiments/joint_coding/main.pbs
```

An optional PBS continuation automates the same gate while logged out. Submit it
instead of manually submitting main:

```bash
qsub -W depend=afterok:PROBE_JOB_ID \
  -v JOINT_PROBE_RUN=artifacts/joint-coding-probe-PROBE_JOB_ID \
  experiments/joint_coding/after_probe.pbs
```

This is a one-CPU, 2GB, 10-minute ceiling job. It starts only after probe exit 0,
verifies audits/source hashes and measured budget, then submits one main GPU job.
If a gate fails, no main job is submitted. The new job ID or failure reason is in
`artifacts/joint-coding-submit-CONTROLLER_JOB_ID/submission.json`.
Do not manually submit another main while the continuation is pending.

Operational note: continuation 540417 passed its checks but its nested qsub call
failed with code 175; the saved error lacks qsub stderr. Main 541535 was therefore
submitted from the login node after verifying no duplicate. Use the manual
submission path above until nested submission has been diagnosed, and always
verify the main job ID. The failed continuation is preserved in artifacts.

The exact job ID includes the server suffix in artifact paths. The probe runs
all subsets and independently compares the first EOS variant against ordinary-
model pruning hooks for every coalition. No GPU inference runs on login nodes.
The main job requires an audited same-source probe and a timing gate before
the GPU guard. It automatically runs the main pilot, both numerical profiles,
independent CPU audits and fixed analyses. Request ceiling: 4h on an exclusively
allocated H100; actual measured budget must pass first. Warm-up and structural
checks are excluded from per-condition timing.

Data and model files are reused from existing ignored artifacts. No download,
new dependency or imported upstream modification is required. Defaults of the
existing runner/verifier preserve older protocols; `variant_all_coalitions`
explicitly enables the new all-subset measurements.

## Outputs and monitoring

```bash
qstat -f JOB_ID
qstat -fx JOB_ID
cat artifacts/joint-coding-main-JOB_ID/results/progress.json
```

Run directories include manifests, source hashes, environment, GPU assignment,
all per-token likelihoods and decoded outputs, `analysis-main/analysis.json`,
`analysis-main/groups.jsonl`, complete event conditions in
`analysis-main/events.json`, matched numerical analyses and
`numerical-comparison.json`. Only completed, audited output is a final result.
Raw arrays remain under ignored `artifacts/`; compact evidence can be versioned.

For CPU re-analysis use the existing virtualenv (the standalone plotting
environment lacks dependencies required by the official scoring module):

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python \
  experiments/joint_coding/analyze.py RUN_DIRECTORY/results \
  --manifest RUN_DIRECTORY/manifest.json --output RUN_DIRECTORY/analysis-main
.venv/bin/python experiments/joint_coding/compare_numerics.py RUN_DIRECTORY
```

This pilot informs a later narrow hypothesis and sample-size decision. New-image
confirmation is not automatically launched or adaptively merged with old results.
