# Status — 17 November 2026

- Original-data minimal-subset analysis complete on all 24 quartet controls from
  four outcome-selected images. Eight original flags retained; six reach quartet
  score with a pair, two require at least a triple. All 21 inclusion-minimal
  improving subsets and all underlying conditions are exported, not just examples.
- Frozen manifests, unchanged images/prompts/targets/candidates and source hashes
  validated. Exact count: **351 conditions + 1,414 variant passes per profile**.
  Two CPU tests pass; Python compilation, shell syntax and diff whitespace pass.
- Cost gate passed: condition work ~454s (7m34s), or ~1,281s (21m21s) with
  50% headroom and 10-minute startup. Requested one-hour ceiling on exclusive H100.
- Job **543173.hpc3-head1.unitn.it** submitted from the login node; last observed
  **Q**, no numerical case measurements started yet. No nested qsub dependency.
  Profiles FP16 eager and FP32 eager are followed by independent audits and
  matched minimal-subset/functional/decoded comparison on CPU.
- Outputs will be under `artifacts/joint-cases-543173.hpc3-head1.unitn.it/`.
  Original findings are not yet numerically confirmed on these cases; no new-image
  confirmation, population-frequency claim, commit or push.

## Completion — checked 18 November 2026

- Job **543173** ran on `hpc3-g05-n02`, **2026-11-17 22:59:27–23:05:38 CET**,
  PBS elapsed **6m10s**, exit **0**. Both profiles completed **351 conditions**
  and passed all audits; no generation was truncated. Final comparison passed.
- All 8 original decoded-complementarity quartet flags remain in FP16 eager;
  **7/8 remain in FP32 eager**. Each of the four images retains at least one
  positive group. The diverse Toronto Star quartet loses its correct answer
  in FP32, so it is not numerically robust as a decoded event.
- The Toronto Star question-top repeat-1 quartet remains positive, but its
  minimum successful subset size changes from 3 to 2. The Absinthe event still
  requires a triple. Fixed original minimal-subset comparisons and all 24
  candidate controls are retained in `results/comparison.json`.
- These are outcome-selected case diagnostics. Seven surviving groups do not
  estimate population frequency, prove shared information or establish practical
  pruning relevance. No larger/new-image experiment was submitted here.

```bash
qstat -f 543173
qstat -fx 543173
cat artifacts/joint-cases-543173.hpc3-head1.unitn.it/fp32-eager/progress.json
```
