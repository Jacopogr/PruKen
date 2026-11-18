# Four-case minimal-subset and precision follow-up

Read [PROTOCOL.md](PROTOCOL.md) first. This is an outcome-selected diagnostic,
not a held-out confirmation. All four pilot images and all six original quartet
candidates per image are included at boundary 0, including nonflagged controls.

Existing-data analysis finds that **6 of the 8 flagged quartets** reach their
score with a pair; **2 require at least a triple**. Some quartets have multiple
inclusion-minimal subsets of different sizes; all are exported, not just the
shortest or most favorable. Singletons often raise reference probability even
when their generated answer does not improve. See `original_analysis/` and
[ORIGINAL_FINDINGS.md](ORIGINAL_FINDINGS.md).

New precision runs: FP16 eager and FP32 eager, **351 conditions and 1,414 variant
passes each**, on the same frozen inputs. Original FP16 FlashAttention outputs
provide the baseline; both new profiles regenerate every answer and measure every
variant. No packages/downloads/upstream modifications are needed. Prior measured
costs project ~7m34s of condition work, or ~21m21s including 50% headroom and
10-minute startup. Request ceiling: 1h, exclusive H100. Queue/IO times can vary.

```bash
python3 experiments/joint_coding/case_followup/prepare.py
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python \
  experiments/joint_coding/case_followup/check.py \
  --output experiments/joint_coding/case_followup/readiness.json
qsub experiments/joint_coding/case_followup/run.pbs
```

All GPU work runs in PBS. `check.py` independently checks frozen cases, candidate
identity, source data hashes, exact coalition counts and runtime budget. Each
profile is audited with the existing official scorer/completeness verifier.
Source/environment/GPU evidence and per-condition timings are saved. The final
CPU comparison holds the original minimal subset IDs fixed across precision and
separately lists any new minimal subsets or new/vanishing quartet flags.

Run outputs are under ignored `artifacts/joint-cases-JOB_ID/`:
`fp16-eager/`, `fp32-eager/`, `analysis-fp16-flash/`, `analysis-fp16-eager/`,
`analysis-fp32-eager/` and final `comparison.json`. Do not report a final numerical
result until both profile audits and that comparison complete.

```bash
qstat -f JOB_ID
qstat -fx JOB_ID
```

The manifest includes four images and eight known quartet events chosen from
past outcomes. These counts cannot estimate population frequencies. A smaller
coalition producing the same answer need not imply every token is individually
uninformative, and a precision-stable decoded effect does not identify shared
information. The output informs a separately frozen new-image hypothesis.
