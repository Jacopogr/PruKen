# Status — 2026-11-16

- Appendix 12 audit completed against imported source: no identifiable sequence
  evaluation implementation found in the pinned snapshot; explicit operational
  metrics documented, no exact sequence-replication claim.
- Frozen 40-image calibration sample (20 initial-boundary / 20 other) and one
  separate known diagnostic. Same candidates and five depths. Main 17,770 conditions.
- Three CPU protocol tests passed; Python and shell syntax checks passed.
- First technical probe `535821`: stopped on FP16 cached-vs-parallel teacher
  probability difference 0.0036915 at `size1_cached_teacher_step1` (max logit
  0.015625). No completed main or semantic comparison produced. Failure retained.
- Retry probe **535843.hpc3-head1.unitn.it** completed with PBS exit 0, walltime
  3m28s on `hpc3-g05-n02`. FP16 eager and FP32 eager teacher controls: 68 conditions
  each; five-image FP16 generation probe: 458 conditions, all audited.
  FP16 eager has 5 probability-bound warnings, FP16 FlashAttention has 3;
  FP32 has none. Strict FP32 cache/parallel max errors: 4.1962e-5 logits and
  5.1260e-6 target probability (0.000513 pp). No generated probe answer hit the cap.
- Matched FP32-eager vs FP16-eager first-probability differences reach **1.1497 pp**
  on these 68 conditions; FP16 eager vs FlashAttention reaches 0.2124 pp. These
  are local observations, not a universal error bound; do not hide them as zero.
- Measured primary probe mean 0.16914 s/condition, linear main-work projection
  3,005.67s (~50min); twice that plus 10min startup is ~110min. Main PBS request
  reduced to **2h**, with an explicit probe-readiness check.
- Main calibration **536201.hpc3-head1.unitn.it** **completed**, exit 0,
  48m47s on `hpc3-g05-n01` (H100), 40 calibration images plus the separate
  known case, all five depths, 17,770 conditions. CPU audit rerun successfully;
  no truncated generation. Full-retention outputs invariant across boundaries.
- Post-run image-paired analysis, selected answers, group effects, numerical
  diagnostics and depth plots are in `calibration_results/`; interpretation and
  repeat commands are in [RESULTS.md](RESULTS.md). Large early marker-probability
  gains do not establish answer utility. Nine other-token full-model answers
  differ from the target only by case and receive full TextVQA credit. The known
  case still flags on first-token probability but generates wrong answers.
- No new GPU experiment submitted during analysis. A new image-disjoint
  confirmation should follow a frozen metric/answer-variant protocol.
- No inference environment/upstream changes, commit or push.

```bash
qstat -fx 535843
qstat -fx 536201
tail -f artifacts/measurement-validity-calibration-536201.hpc3-head1.unitn.it/job.log
```
