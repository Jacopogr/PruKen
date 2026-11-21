# OCR comparison status — verified 2026-11-16

- Preparation: all 200 original OCR prompts match the official source exactly.
  All candidate IDs, targets, thresholds and layers match completed no-OCR job
  `530920.hpc3-head1.unitn.it`. Manifest saved before submission.
- Tests: three OCR restoration tests and five existing protocol tests pass.
  Repeated no-OCR audit passes after explicit OCR-mode support was added to
  the shared runner/auditor. Previous results/source snapshots are preserved.
- Probe `531006.hpc3-head1.unitn.it`: completed on `hpc3-g05-n01`, PBS exit 0,
  walltime 1m38s. Audit confirms OCR enabled, 592 conditions, 40 quartet/depth
  records and 10 full-retention checks. Cached/uncached and full-retention
  logit/probability discrepancies are exactly zero.
- Main `531007.hpc3-head1.unitn.it`: submitted with
  `afterok:531006.hpc3-head1.unitn.it`; released automatically after the passed
  probe/audit. **Completed with PBS exit 0**, 30m16s on `hpc3-g05-n02`.
  All 114,830 conditions, 8,000 quartet/depth records and 1,000 full-retention
  checks are present. Observed full-retention discrepancies exactly zero.
- Independent CPU audit and condition-by-condition OCR/no-OCR pairing passed.
  All targets, retained coalitions and example metadata match except the prompt.
- [RESULTS.md](RESULTS.md): diversity's early utility advantage persists; original
  negligible-singletons/high-joint events remain absent at every sampled depth.
  Equal-image-weighted analysis and 5,000 paired image-bootstrap resamples saved.
- No further GPU job, commit or push.

```bash
qstat -fx 531006 531007
tail -f artifacts/representation-groups-ocr-probe-531006.hpc3-head1.unitn.it/job.log
tail -f artifacts/representation-groups-ocr-explore-531007.hpc3-head1.unitn.it/job.log
```

For completed jobs use `qstat -fx JOB_ID` and check PBS exit 0 plus
`results/complete.json` and `results/audit.json`.
