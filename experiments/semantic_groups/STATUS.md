# Status — 2026-11-16

- Official Rosetta OCR v0.2 validation file downloaded (9,830,753 bytes) after
  quota/license/source checks; raw data under Git-ignored `artifacts/`.
- Input manifest frozen: all 200 OCR questions, unchanged prior controls/targets,
  89 questions (89 images) eligible for two distinct same-word quartets.
- Four CPU policy tests passed; Python compilation and shell syntax checks pass.
- Probe **533584.hpc3-head1.unitn.it**: completed with PBS exit 0 in 1m16s on
  `hpc3-g05-n01`. Candidate and output audits passed: 1,008 conditions, 70
  group/depth records, 10 full-retention checks; observed discrepancies zero.
- Main submitted: **533941.hpc3-head1.unitn.it**, with
  `afterok:533584.hpc3-head1.unitn.it`. It can run only after selection, inference,
  independent candidate audit and output audit of the probe pass. Released and
  **completed on `hpc3-g05-n01`, PBS exit 0, walltime 44m14s**.
- Main selection audit passed for all 200 questions, 2,578 candidate quartets,
  including 89 word-eligible questions. Frozen manifest implies exactly 181,200
  unique conditions across five depths. All conditions and all 12,890 group/depth
  records are present; output audit repeated successfully, 1,000 exact-zero
  full-retention checks. Selection and output audits passed.
- [RESULTS.md](RESULTS.md): question policies increase early utility; mean excess
  remains negative. Same-word has no clear matched advantage. Two original-flag
  quartets occur on one image, both targeting the standalone boundary token
  29871 and each containing three padding-region patches. No strict event or
  later original-flag event. Metric unchanged; cases are not semantic confirmation.
- Expected main workload: 12,890 group/depth records, at most 195,350 conditions,
  approximately 45–60 minutes once allocated (estimate, not measured).
- No commit or push. No inference/model environment changes.

```bash
qstat -fx 533584 533941
tail -f artifacts/semantic-groups-probe-533584.hpc3-head1.unitn.it/job.log
tail -f artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it/job.log
```

See [README.md](README.md) for selection, eligibility, validation and analysis.
