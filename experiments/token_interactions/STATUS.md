# Interaction study status — 2026-11-15

## Technical probe: passed

Job `530750.hpc3-head1.unitn.it` completed on g05-n02 with PBS exit 0, from
16:29:36 to 16:33:12 CET (PBS walltime 3:35). Exclusive ownership and the H100
CUDA/FlashAttention guard passed. The probe contains 5 questions, boundaries
0 and 24, 140 conditions and 40 evaluated pairs.

All 10 full-suffix checks matched the unmodified logits **exactly**. All 10
cached-pair versus uncached end-to-end intervention checks, and their repeated
pair checks, also matched exactly (max logit and target-probability error 0).
An independent CPU audit checked record counts, manifest hash, target consistency,
position lengths, probability/log-probability consistency, and interaction arithmetic.

Measured scoring suffixes total 2.483 seconds, excluding load, prefix, reference,
warm-up and validation passes. This short probe is implementation validation,
not evidence for prevalence or absence of joint coding. No fixed-threshold
low-isolated/high-joint event occurred among its 40 pair/depth observations.

Original output: `artifacts/interactions-probe-530750.hpc3-head1.unitn.it/`.

## Exploration: completed and audited

Job `530759.hpc3-head1.unitn.it` completed on g05-n02 with PBS exit 0, from
16:34:29 to 16:49:02 CET on 2026-11-15 (walltime 14:32). All 50,000 conditions,
16,000 pair/depth records and 1,000 exact full-suffix checks are present.
The independent CPU audit passed. See [RESULTS.md](RESULTS.md) for observations
and limitations; [exploration_summary.json](exploration_summary.json) preserves
the lightweight numeric evidence and hashes of the complete original files.

No sampled pair satisfied the predeclared low-isolated/high-joint event.
Strong nonadditivity appears in some early cases, whose singleton gains are
already nonnegligible. This does not exclude other pairs or higher-order groups.

```bash
qstat -fx 530759.hpc3-head1.unitn.it
python3 experiments/token_interactions/verify.py artifacts/interactions-explore-530759.hpc3-head1.unitn.it/results
```

Raw outputs and logs remain local and Git-ignored under
`artifacts/interactions-explore-530759.hpc3-head1.unitn.it/`. No new job was
submitted during this audit; no commit or push was performed. Confirmation,
quartet/OCR and numerical controls remain future work.
