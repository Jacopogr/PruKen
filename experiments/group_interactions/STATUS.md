# Quartet/no-OCR study status — 2026-11-15

## Technical probe completed

Job **530822.hpc3-head1.unitn.it** completed successfully on g05-n02 with PBS
exit 0, 17:23:01–17:23:45 CET (PBS walltime 43 seconds).

- Five fixed questions, boundaries 0/24, two quartets per question.
- All **320 conditions** and **20 quartet/depth records** present.
- Ten full-retention checks, 50 cached-versus-uncached checks across subset sizes
  0–4, and ten repeated-quartet checks: maximum logit/probability error **0**.
- All no-OCR prompt, subset completeness, target, position and probability checks
  passed. Inclusion-exclusion terms reconstruct the measured joint gains.
- GPU ownership/FlashAttention guard passed; scoring suffix time 5.307 seconds,
  excluding other work. CPU protocol tests also pass.

Original evidence is local under
`artifacts/groups-noocr-probe-530822.hpc3-head1.unitn.it/`. No scientific prevalence
claim is drawn from these five examples.

## Main exploration completed and audited

Job **530826.hpc3-head1.unitn.it** completed on g05-n02 with PBS exit 0,
17:25:24–17:56:54 CET on 2026-11-15. PBS walltime 31:28. All **122,000 conditions**,
**8,000 quartet/depth records** and **1,000 exact full-retention checks** are present.
Automatic and repeated post-run CPU audits pass. See [RESULTS.md](RESULTS.md)
for the measured outcome, the exploratory case and interpretation limits.

There are no fixed-threshold low-singletons/high-joint or strict all-proper-low
cases. Selected early groups show nonadditivity, while late average effects are
small. No broad synergy, horizon or OCR-causality claim is established.

```bash
qstat -fx 530826
cat artifacts/groups-noocr-explore-530826.hpc3-head1.unitn.it/results/complete.json
cat artifacts/groups-noocr-explore-530826.hpc3-head1.unitn.it/results/audit.json
```

No new job was submitted during the audit. Raw results remain in Git-ignored
artifacts; compact summaries and one selected 16-condition case are versionable.
Original pair/OCR results remain unchanged. No commit or push was performed.

## Matched subset-size analysis

A CPU-only [distributional comparison of sizes 1–4](analysis/README.md) now
includes equal-image weighting, clustered uncertainty, frequency and scale checks,
and exportable figures. It uses the same no-OCR inputs and all subsets of each
quartet; no new model inference was performed.
