# Status

- Frozen protocol and nested 500/200-image samples prepared before new-image
  inference. Existing dataset archive used; no network download or new dependency.
- Three finite-set aggregation tests and three previous sequence-protocol tests
  passed. Python compilation and shell syntax checks passed.
- Probe `538444.hpc3-head1.unitn.it` completed on `hpc3-g05-n01` at
  2026-11-16 23:41:11 CET, exit 0, walltime 4m04s. All three stages audited;
  458 FP16 generation conditions and 68 each FP16/FP32 eager conditions.
  New EOS-variant checks passed. Numerical differences remain documented in
  [NUMERICAL_CHECKS.md](NUMERICAL_CHECKS.md) and `probe_results/`.
- CPU preflight passed on all 500 images: disjointness, image checksums/decode,
  prompt/question spans, reference/variant tokenization and context limits.
- Measured conservative projections: 4.86h for 200 images, 12.12h for 500;
  corresponding budgets with headroom 6.97h and 17.14h. Both readiness gates passed.
- Scheduler inspection: idle H100 nodes g05 belong to shortGPUQ/cibioGPUQ;
  H100 nodes g06 support commonGPUQ but both had their GPUs allocated. The main
  500-image job `538448.hpc3-head1.unitn.it` was submitted at 23:41:53 CET and
  remained queued after >60 seconds (`Insufficient amount of resource: queuelist`).
  It was cancelled at 23:43:33 CET, before starting, and cancellation was verified
  before the 200-image request. No 500-image inference ran.
- The fixed nested 200-image sample is the selected confirmation cohort; the
  decision was based solely on scheduling, before observing its outcomes.
- Main job **538449.hpc3-head1.unitn.it** started immediately on
  `hpc3-g05-n01` at **2026-11-16 23:43:52 CET**, state R, shortGPUQ,
  one H100 requested with exclusive placement and 7h55 walltime ceiling.
  Readiness gate passed. Estimated work ~4h52; startup, auditing and generation
  variability add uncertainty. Raw outputs:
  `artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it/`.
- **Completed 2026-11-17 03:37:14 CET**, exit 0, PBS elapsed 3h53m20s.
  All 88,230 conditions and 1,000 units passed the job's CPU audit; 46,760 variant
  passes, no truncated generation. Primary contrast +5.85 pp [2.85, 9.30],
  13 improved images, 187 unchanged, 0 worse. Full model 64.05%, first-token
  selector 41.10%, weighted-variant selector 46.95% at boundary 0.
  See [RESULTS.md](RESULTS.md) for limitations, depth profiles and evidence.
- Post-run audit rerun on all conditions passed. Frozen protocol, primary-analysis,
  engine and selector source hashes match the executed snapshot. Descriptive
  exports verify full-retention invariance across depth; all score-changing
  cases, candidate-selection margins, answers, plots and checksums are saved
  under `results200/`. Potential numerical ranking sensitivity remains explicit.
- Post-confirmation component analysis completed on saved token probabilities;
  see [ABLATIONS.md](ABLATIONS.md). All repeated original selections and
  canonical mean/sum rank identities checked. These analyses are exploratory.
- New numerical-check cohort frozen: 20 images selected by IDs alone (seed
  2026111705), separately reported 13 score-changing cases, no overlap, 33 total.
  Boundaries 0/24, empty/full + six quartets, at most 528 conditions per profile,
  including variants and generation under FP16 FlashAttention, FP16 eager, FP32
  eager. Manifest and interpretation fixed before new numerical outcomes.
- Setup attempts 539977 and 539987 stopped before measurement: respectively a
  malformed PBS directory-change line and GPU-environment source line. Corrected
  scripts and logs preserved; no numerical results from these attempts.
- Numerical job **539989.hpc3-head1.unitn.it** submitted with a two-hour ceiling
  in shortGPUQ, exclusive H100 placement. Observed running on `hpc3-g05-n01`,
  start **2026-11-17 10:48:45 CET**, producing candidate measurements (over 200
  FP16 FlashAttention conditions verified as written). Full FP32 results are
  not yet available at this status revision. Each profile is automatically
  audited, followed by `robustness_analysis.py` after all three complete.
  Outputs: `artifacts/measurement-robustness-539989.hpc3-head1.unitn.it/`.
- **Numerical job completed 2026-11-17 11:08:43 CET**, exit 0, PBS elapsed
  **19m57s**. All three profiles have 528 conditions and passed their audits;
  no truncated generation. Final numerical analysis passed.
  At boundary 0, the FP16 repeat reproduces original measurements and answers
  exactly on all 33 images. Random20: no selector-score difference in any profile,
  although some selected groups change. Diagnostic13: 12 of the original 13
  improvements remain under FP32, one becomes a tie, none becomes a deterioration.
  These outcome-selected cases do not estimate a population effect, and the full
  200-image FP32 contrast has not been measured. See `robustness_results/`.
- No commit or push.

```bash
qstat -f 538449
qstat -fx 538449
cat artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it/results/progress.json
```
