# Fresh-image confirmation — 17 November 2026

The frozen primary contrast favors **finite-set, TextVQA-weighted answer likelihood**
over first canonical-token probability when choosing among six visual quartets:
**+5.85 percentage points in generated TextVQA score**, paired image bootstrap
95% interval **[+2.85, +9.30] pp**. Of 200 new images, 13 improve, 187 have the
same score, and none deteriorate. This is the prespecified comparison at boundary
0, with 10,000 bootstrap draws and seed 2026111703; other contrasts are exploratory.

## Execution and integrity

Job **538449.hpc3-head1.unitn.it**, shortGPUQ, exited successfully at
**03:37:14 CET on 17 November**, after starting at 23:43:52 on 16 November.
PBS reports **3h53m20s** elapsed, using one H100 NVL on `hpc3-g05-n01` with
exclusive placement. All **88,230 unique conditions**, 1,000 image/depth units
and **46,760 variant passes** completed. No generation hit the 128-token limit;
the longest observed output has 41 tokens including EOS.

The cohort contains 200 unique images disjoint from all prior baseline/exploratory
images. The fixed 500-image request remained queued and was cancelled before
execution; the nested 200-image fallback was chosen by scheduling, before its
outcomes were examined. There are 39 initial-boundary references and 161 other
references. Variants average 5.845 per image (maximum 27).

Configuration: LLaVA-1.5-7B revision `4481d270cc22fd5c4d1bb5df129622006ccd9234`,
CLIP revision `ce19dc912ca5cd21c8a653c79e251e808ccabcd1`, FP16 without
quantization, PyTorch 2.1.2/CUDA 12.1, Transformers 4.37.2,
FlashAttention 2.5.9.post1. Official OCR prompts, visual offset 35 and original
RoPE positions are preserved. Candidate IDs are fixed across depth.

The job's CPU audit passed frozen-target/prompt, completeness, arithmetic,
variant-weight and official per-condition scoring checks. Full-retention metrics,
variant likelihoods and generated token sequences are identical across all five
boundaries for every image. A post-run re-execution of the audit and frozen
analysis accompanies these exports; raw data and source hashes remain available.

## Primary comparison

For each image, each measurement chooses one of the same six retained quartets
(two uniform, two representation-diverse, two question-top), with the fixed tie
rule in [PROTOCOL.md](PROTOCOL.md). The selected group's generated answer is
then scored against all ten annotations using the official evaluator.

| Boundary-0 condition/selector | Mean TextVQA score |
|---|---:|
| Empty visual set | 31.45% |
| Quartet chosen by first canonical-token probability | 41.10% |
| Quartet chosen by canonical mean log likelihood | 43.95% |
| Quartet chosen by unweighted variant likelihood | 45.90% |
| Quartet chosen by score-weighted variant likelihood (primary) | **46.95%** |
| Best available quartet according to actual generated score | 47.60% |
| Full 576 visual tokens | 64.05% |

The last-but-one row is an additional descriptive upper bound within the six
candidates. The weighted measure comes within 0.65 pp of it on this cohort;
this does not establish that it is optimal on other candidates or data.
The full-model score concerns a different retention budget and remains much higher.

Weighted-variant selection chooses a different quartet from first-token selection
on 132/200 images. All six candidates have identical generated scores on 153/200
images, leaving limited opportunity to improve the practical endpoint. Equal score
does not imply equal generated text, equal likelihood, or equivalent information.

The improvements are not confined to boundary-piece targets:

| Reference stratum | Images | Improved / unchanged / worse | Mean difference |
|---|---:|---:|---:|
| Starts with standalone piece 29871 | 39 | 3 / 36 / 0 | +7.69 pp |
| Other initial token | 161 | 10 / 151 / 0 | +5.40 pp |

These stratum estimates are descriptive secondary analyses, with different
content and answer-length distributions; they do not isolate tokenizer causality.

Examples from the complete list of 13 score-changing cases:

| Question ID | First-token selector's answer | Weighted-variant selector's answer | Score change |
|---|---|---|---:|
| 37951 | Glass | Borosilicate | 0 → 1 |
| 38367 | White | Black | 0 → 1 |
| 38506 | 1990 | 2005 | 0 → 1 |
| 37009 | 16 | 1 | 0 → 1 |
| 35081 | Toilet | Toto | 0 → 1 |
| 35809 | 1989 | 1895 | 0 → 1 |

The selected groups produce these already recorded answers; the metric does not
edit their text. All 13 cases, including the two partial-credit improvements,
are in `results200/diagnostics.json`, with prompts, annotations, group IDs and margins.

## Depth and secondary measurements

| Intervention boundary | First-token selector | Weighted-variant selector | Difference, 95% pointwise interval (pp) |
|---|---:|---:|---:|
| **0 — primary** | 41.10% | 46.95% | **+5.85 [2.85, 9.30]** |
| 8 | 53.40% | 55.50% | +2.10 [0.50, 4.10] |
| 16 | 56.90% | 58.75% | +1.85 [0.40, 3.70] |
| 24 | 63.35% | 63.35% | 0.00 [0.00, 0.00] |
| 28 | 62.55% | 62.90% | +0.35 [0.00, 1.05] |

Depths beyond 0 are exploratory, without multiple-comparison correction. At 24,
198/200 images give the same score across all six groups; at 28, 199/200 do.
A zero empirical bootstrap interval can reflect score ties in a finite sample;
it is not proof of population equivalence or literal absence of information.
Deep empty conditions preserve image-conditioned text and earlier-layer caches.

At boundary 0, the secondary unweighted-variant contrast is +4.80 pp
([+1.55, +8.45]), while canonical mean log likelihood gives +2.85 pp
([+0.70, +5.50]). The weighted measure's primary gain cannot be attributed solely
to score weights: there is also a favorable secondary signal without weights.
These comparisons do not separately identify effects of EOS, capitalization,
answer aliases, sequence length, log aggregation or score weighting.

For context, averaging both quartets per policy gives boundary-0 scores of
32.20% (uniform), 39.30% (diverse), and 41.45% (question-top). These descriptive
policy means do not replace the frozen, paired measurement-ranking contrast.

## Numerical and statistical limits

The primary comparison was fixed before new-image inference and uses image-level
pairing. It gives evidence for better answer-utility ranking **within this specific
candidate/intervention protocol**. It does not prove the first-token measure has
no useful signal: its selected score exceeds the empty condition, and its behavior
can correlate with other measures. It does not by itself demonstrate joint coding.

Both selectors use ground-truth references. The weighted measure also uses the
same scoring rule as the endpoint, intentionally aligning it with the task.
This is an informative diagnostic oracle comparison, not a deployable pruning
method or a causal isolation of why the original measurement underperforms.
Retaining four of 576 tokens at boundary 0 is a severe intervention, and one
model/dataset/prompt/candidate regime limits generalization. The paper's own
sequence diagnostic has different implementation details; this is not its exact
replication or a refutation of the information horizon.

Finite-set likelihood includes EOS-terminated, deduplicated annotation-derived
spellings. It omits other valid strings/token paths and includes no model-output-
derived variants. Because whole sequence probabilities are accumulated in log
space, tiny values remain comparable; this does not remove all formatting bias.

Main-run full-retention structural checks have no probability warnings. Prefill
versus parallel teacher first-probability differences nevertheless reach
**0.47324 pp** across pruned conditions. The old-image numerical probe observed
FP32-eager versus FP16-eager finite-set log-mass differences up to **0.03286 nats**
on only 12 matched finite-set conditions. This is not an error bound. Three of
the 13 improved cases have winner-versus-runner-up weighted-metric margins below
that observed difference (37939, 38506, 39400). Margins alone do not establish
instability or stability: **FP32 rank and generation robustness on the fresh
cohort has not been measured**. A suitable follow-up must report both selectors,
not selectively validate only the winning metric.

Generated-prefix coverage is incomplete in 11,649/88,230 conditions. The primary
comparison uses full teacher-forced EOS-terminated variants and actual generation,
so it does not depend on that partially covered secondary prefix metric.

## Assessment and next steps

This is the strongest result obtained so far for the measurement-validity direction:
a prespecified task-utility contrast on new images favors accounting for accepted
answer variants over a single reference token. The most defensible project claim
is conditional and concrete: **visual-token utility rankings depend on how answer
probability is defined, and task-aligned reference sets can improve those rankings**.
It is premature to claim that the paper's central horizon result is wrong or that
shared visual coding has been established.

Next, freeze a numerical robustness check on an outcome-blind subset of this
cohort, with all score-changing cases as a separately labelled diagnostic, and
compare both selectors under FP16/FP32. Add controlled ablations that isolate
canonical EOS likelihood, case variants, annotation aliases and score weights.
These can use the existing recorded variant token probabilities where available,
but must be labelled post-run exploratory. Further inference or expansion to the
remaining 300 images needs a new fixed purpose; do not pool adaptive extension
with the original confirmatory estimate as though sample size were fixed at 500.
No additional job was submitted during this analysis.

## Cost and reproduction

| Component | Measured time |
|---|---:|
| Model loading | 3.489s |
| Canonical teacher-forcing passes | 2,663.407s (44m23s) |
| Greedy generation, decoding and official scoring | 9,542.463s (2h39m02s) |
| Answer-variant likelihood passes | 1,479.345s (24m39s) |
| Total measured condition work | 13,685.214s (3h48m05s) |
| PBS job elapsed | 3h53m20s |

Warm-up and structural validation are excluded from condition times. Peak GPU
allocated memory including weights is **13.887 GiB**. Observed work averages
**68.426s/image**; extrapolating the same protocol to 500 images gives **9.50h**
plus setup/validation/queue time. The earlier conservative 12.12h forecast included
probe validation overhead in each variant-pass cost. These are elapsed execution
estimates; exclusive placement can reserve a whole node.

The frozen primary script is `analyze.py`. `export_results.py` adds clearly labelled
descriptive diagnostics and plots. The raw run remains under ignored
`artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it/`; compact
evidence and hashes are in [results200/](results200/).

```bash
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
.venv/bin/python experiments/measurement_validity/verify.py \
  --manifest artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it/manifest.json \
  artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it/results
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python \
  experiments/measurement_confirmation/analyze.py \
  artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 artifacts/analysis-env/bin/python \
  experiments/measurement_confirmation/export_results.py \
  artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it \
  --output experiments/measurement_confirmation/results200
```

No commit or push; pre-existing changes preserved.
