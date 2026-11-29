# Fig. 6b reproduction with three information estimators

LLaVA-1.5-7B, TextVQA val with OCR prompts, 1000 questions on 932 images. Unpruned score 59.27% (paper, full val: 58.3). Intervals: 95% paired bootstrap, images resampled.

## Primary contrasts (pp)

- Paper headline, first token, K10, keep 144, minus unpruned: +1.94 [+0.27, +3.62]
- Ours (C) minus first token (A), mean over 12 layer x budget cells: +3.59 [+2.82, +4.37]
- Appendix sequence (S) minus first token (A), same average: +0.48 [-0.15, +1.09]
- Secondary: C minus S, same average: +3.11 [+2.40, +3.83]

## Accuracy by cell (%)

| K | Keep | A | C | S | Random | Paper A | Paper S | C - A (pp) | S - A (pp) | A - unpruned (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| 0 | 72 | 56.00 | 61.15 | 57.29 | 47.31 | 57.6 |  | +5.15 [+3.08, +7.22] | +1.29 [-0.22, +2.80] | -3.27 [-5.68, -0.89] |
| 0 | 144 | 57.55 | 62.33 | 57.69 | 50.83 | 59.1 |  | +4.78 [+2.90, +6.74] | +0.14 [-1.32, +1.56] | -1.72 [-3.96, +0.51] |
| 1 | 72 | 60.06 | 64.08 | 60.09 | 47.25 | 61.4 |  | +4.02 [+2.44, +5.59] | +0.03 [-1.20, +1.28] | +0.79 [-1.24, +2.83] |
| 1 | 144 | 60.49 | 64.17 | 60.18 | 50.31 | 61.3 |  | +3.68 [+2.05, +5.25] | -0.31 [-1.66, +1.00] | +1.22 [-0.75, +3.25] |
| 3 | 72 | 60.57 | 64.30 | 60.92 | 47.80 | 61.7 | 60.4 | +3.73 [+2.08, +5.38] | +0.35 [-0.95, +1.62] | +1.30 [-0.71, +3.29] |
| 3 | 144 | 60.52 | 63.92 | 60.87 | 49.76 | 61.5 | 60.4 | +3.40 [+1.78, +5.04] | +0.35 [-1.08, +1.78] | +1.25 [-0.74, +3.27] |
| 10 | 72 | 61.77 | 65.15 | 61.80 | 50.25 | 61.9 | 60.7 | +3.38 [+2.09, +4.76] | +0.03 [-1.21, +1.22] | +2.50 [+0.78, +4.24] |
| 10 | 144 | 61.21 | 64.20 | 61.50 | 53.38 | 61.5 | 61.0 | +2.99 [+1.74, +4.29] | +0.29 [-0.94, +1.53] | +1.94 [+0.27, +3.62] |
| 16 | 72 | 60.85 | 64.02 | 62.02 | 53.93 | 61.2 |  | +3.17 [+2.01, +4.42] | +1.17 [+0.04, +2.33] | +1.58 [+0.18, +2.95] |
| 16 | 144 | 60.45 | 64.37 | 62.10 | 55.26 | 61.3 |  | +3.92 [+2.76, +5.15] | +1.65 [+0.57, +2.77] | +1.18 [-0.13, +2.52] |
| 20 | 72 | 60.42 | 62.91 | 60.94 | 56.93 | 60.9 |  | +2.49 [+1.46, +3.58] | +0.52 [-0.24, +1.29] | +1.15 [+0.10, +2.23] |
| 20 | 144 | 60.39 | 62.79 | 60.68 | 57.24 | 60.9 |  | +2.40 [+1.38, +3.49] | +0.29 [-0.50, +1.10] | +1.12 [+0.00, +2.27] |

Audit: 44626 generations, 39 hit the 128-token cap (included). Max |S step-1 − A| = 3.99e-03. Validation on 12 layer records, max errors {"upstream_p1_errors": 0.00066, "s_reference_errors": 0.00204, "native_errors": 0.0}. Windows where free-running decoding emitted EOS before the reference ended: 15.2%.

[Protocol](../PROTOCOL.md) · [Summary](summary.json) · [Per-question scores](per_question.csv) · [Figure](fig6b_reproduction.pdf)
