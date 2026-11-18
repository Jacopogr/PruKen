# Status — 17 November 2026

- Frozen all-subset pilot and outcome-blind numerical subset prepared. Counts,
  IDs and checksums in `preparation.json` and the three manifests.
- Four functional-contrast tests pass (additive cancellation, pair-only excess,
  pure four-way term, discrete complementarity without full-order necessity).
  Existing sequence/variant tests pass; Python/shell syntax checks pass.
- Technical probe **540406.hpc3-head1.unitn.it** submitted. Main inference must
  await complete audited output and the measured runtime gate.
- Probe observed **Q**, waiting for an assignable exclusive H100; no inference
  has started yet. All compatible nodes have running jobs. Their walltime
  ceilings do not guarantee when they will release resources.
- CPU continuation **540417.hpc3-head1.unitn.it** registered with
  `afterok:540406.hpc3-head1.unitn.it`, observed **H / dependency hold d**. This is
  the expected dependency hold, not an allocation error. After the probe succeeds,
  it audits source/results and measured budget, then submits one main pilot.
  The main job ID will appear in
  `artifacts/joint-coding-submit-540417.hpc3-head1.unitn.it/submission.json`.
  No main GPU job has been submitted yet; do not manually duplicate the pipeline.
  PBS jobs survive logout. Failure of the probe/gate prevents main submission.
- Completed measurement study consolidated in
  [STUDY_SUMMARY.md](../measurement_confirmation/STUDY_SUMMARY.md), linking
  confirmation, formatting/alias/weight ablations and numerical controls.
- No main-pilot or new-image confirmation result is claimed yet. No commit/push.

## Update — probe completed and main submitted

- Probe **540406** completed on `hpc3-g05-n01`, 2026-11-17 13:01:14–13:03:28
  CET, exit 0, PBS walltime 2m13s. All 340 conditions and 512 variant passes
  audited successfully; new all-subset analysis completed, 24 group/depth records.
- CPU gate **540417** passed source, completeness and timing checks, but its
  subsequent qsub call exited **175**. The helper captured but did not persist
  qsub stderr, so the precise reason cannot be established from its saved log.
  It did not submit the main job. Do not rely on unattended nested submission
  without verifying the resulting job ID; failure records are preserved.
- Measured projection: main 5,010.8s, FP16 eager 342.8s, FP32 eager 1,347.2s;
  total **6,700.8s (~1h52)**, or **~2h58** with 50% headroom and startup,
  within the 4-hour ceiling. These are projections, not completion guarantees.
- After verifying no active/duplicate user job, main **541535.hpc3-head1.unitn.it**
  was submitted from the login node using the unchanged validated source and
  original probe path. Last observed state **Q**, waiting for assignable resources.
  Raw output will be `artifacts/joint-coding-main-541535.hpc3-head1.unitn.it/`.
  No main-pilot result or start time is claimed yet.

## Update — GPU measurements complete, CPU export repair

- Main **541535** ran on `hpc3-g05-n02`, 2026-11-17 15:31:56–17:02:20 CET,
  PBS elapsed **1h30m23s**. All GPU measurements completed: main 8,790 conditions,
  FP16 eager 704, FP32 eager 704. All three CPU audits passed, no truncations.
- PBS exit status is **1** because the final comparison exporter attempted to
  serialize a NumPy int64 count. No inference or scoring failed. The sign-change
  count is now explicitly cast to Python int; the CPU comparison is rerun on
  existing saved group effects. Original source snapshot/logs are preserved.
- Main pilot has 8 decoded-complementarity group/depth events on 4 images, all
  at boundary 0. None exceeds every proper subset; no historical first-token
  flags. These events lie outside the four-image numerical subset and are not
  FP32-verified. A small numerical subset without events cannot validate them.
- No additional GPU job was submitted for the export correction.
- Corrected CPU comparison **completed successfully**. Compact analyses, events,
  audits, numerical comparison and repair provenance are in `results/` with
  checksums. PBS's historical exit 1 is retained; this is a recovered CPU-export
  failure, not a scheduler-success claim.

## Four-case follow-up

- Original FP16 minimal-subset analysis completed: six flagged quartets have
  successful pairs, two require triples; singleton probability effects can be
  substantial despite unchanged decoded score. All qualifying minimal subsets
  are retained in `case_followup/original_analysis/`.
- Case diagnostic **543173.hpc3-head1.unitn.it** submitted, last observed Q.
  All six quartet controls and all subsets for all four outcome-selected images
  are included at boundary 0, 351 conditions/profile. FP16/FP32 eager with actual
  generation, plus fixed original FlashAttention baseline. See
  [case_followup/PROTOCOL.md](case_followup/PROTOCOL.md). No new-image confirmation
  has been launched; these cases cannot supply a population-frequency estimate.

```bash
qstat -f 541535
qstat -fx 541535
```

```bash
qstat -f 540406
qstat -f 540417
cat artifacts/joint-coding-submit-540417.hpc3-head1.unitn.it/submission.json
```
