# Execution status — 2026-11-15

- Probe job: `530919.hpc3-head1.unitn.it`, completed and passed its audit:
  five questions, four criteria, boundaries 0/24, 592 unique conditions,
  40 quartet/depth records and 10 full-retention checks. Maximum observed
  cached/uncached and full-retention logit/probability discrepancy: exactly zero.
  GPU guard passed; NVIDIA H100 NVL, 95,830 MiB, exclusive `hpc3-g05-n02`.
- Main job: `530920.hpc3-head1.unitn.it`, submitted with
  `afterok:530919.hpc3-head1.unitn.it`; **completed with exit 0**, walltime
  30m37s on `hpc3-g05-n02`, starting at 18:40:12 CET.
  114,830 unique conditions, 8,000 quartet/depth records, 1,000 exact-zero
  full-retention checks. Independent CPU audit repeated successfully.
- Same isolated inference environment as the preceding runs. No packages,
  checkpoint weights, images or upstream source changed.
- CPU tests: two selection tests and five existing quartet protocol tests pass.
  The existing 122,000-condition quartet audit passes after the shared harness
  gained an optional manifest and configurable probe criteria.
- Comparison and limitations: [RESULTS.md](RESULTS.md). Diverse groups have
  larger early joint gain but negative mean additive excess. Original negligible-
  singletons/high-joint events remain absent for every criterion and depth.

```bash
qstat -fx 530919 530920
tail -f artifacts/representation-groups-probe-530919.hpc3-head1.unitn.it/job.log
tail -f artifacts/representation-groups-explore-530920.hpc3-head1.unitn.it/job.log
```

See [README.md](README.md) for the frozen selection/evaluation/analysis protocol.
No commit or push performed.
