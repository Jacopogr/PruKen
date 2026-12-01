# Project review: visual-token interactions and measurement validity

**Evidence cutoff: 16 November 2026.** Prepared for the two-person Advanced
Computer Vision project and the 15-minute presentation on 1 December 2026.
This document consolidates completed work; recommendations below are not
experiments already performed. It supersedes prospective next-step suggestions
in earlier individual run reports, while preserving those reports as history.

## 1. Executive assessment

The project has a working, audited HPC experiment pipeline and a substantial
exploratory study of visual-token interactions in LLaVA-1.5-7B on TextVQA.
It has **not established robust semantic joint coding**, a new pruning algorithm,
or a refutation of the information horizon.

Three substantive findings currently stand:

1. Candidate selection affects early first-target-token utility: diversity and
   question-attention criteria yield larger gains than uniform sampling under
   the tested intervention. Their mean excess over singleton additivity is
   negative; higher utility does not establish higher complementarity.
2. Sampled group effects decline substantially with decoder depth. No policy
   reveals a large late-layer mean benefit in the current measurement.
3. The first-target-token measurement has a concrete interpretation limitation:
   **41/200 frozen references begin with the standalone SentencePiece boundary
   token 29871 (`▁`)**. The only two threshold-positive semantic-study quartets
   both concern that token, on one image, with three padding patches per quartet.
   They do not establish improved prediction of the answer's content.

The most promising next contribution is a **measurement-validity study**:
quantify when first-token effects track answer content and when they do not.
This is a research direction supported by a diagnostic finding, not yet a
demonstrated failure of the paper's aggregate conclusions.

## 2. What has been built and verified

- Official source imported with provenance and license, pinned to
  `75909b2936a13d7214e83514f0bc0cb9cc91139e`; see [UPSTREAM.md](UPSTREAM.md).
  Only recorded upstream adaptation initializes `K=None` for unpruned inference.
- Pinned LLaVA-1.5-7B (`4481d270cc22fd5c4d1bb5df129622006ccd9234`) and CLIP
  ViT-L/14-336 (`ce19dc912ca5cd21c8a653c79e251e808ccabcd1`) assets.
- Isolated inference environment: Python 3.11.3, PyTorch 2.1.2+cu121,
  Transformers 4.37.2, FlashAttention 2.5.9.post1, FP16 without quantization.
  CPU analysis uses a separate environment; no training was performed.
- H100 NVL GPUs (95,830 MiB reported capacity), batch 1, deterministic greedy
  generation for answer baselines. Model load, inference and memory recorded;
  warm-up excluded from reported inference timings.
- Verified offset 35, 576 original patches, actual pruning counts and retained
  indices. Full inference, DivPrune and random second-stage paths work.
- PBS submission scripts, a GPU ownership/exclusivity guard, source/config
  snapshots, manifests, hashes, raw conditions, per-example answers and audits.
- Cached-prefix intervention harness with exact subset coverage and independent
  arithmetic audits. Across the five main interaction studies: **5,000
  full-retention checks**, all with zero observed logit/probability discrepancy.
  Technical probes additionally compare cached and uncached interventions.

The scheduler/device inventory mismatch observed on a shared node was not fixed
administratively. Exclusive node placement plus the guard is the verified
workaround. One GPU is used, but a whole node may be reserved. Reported GPU
capacity is not the experiment's measured consumption.

The collaborator's independent clone/reproduction has not been independently
audited here. Local successful execution is established; independent cross-user
reproduction should not be claimed solely from the existence of a clone.

## 3. Experiment inventory and actual sample size

| Experiment | Main PBS job | Prompt | Completed workload | Walltime |
|---|---|---|---|---|
| First-20 execution baseline | 514037 | OCR | 80 generated answers | 2m32s |
| 200-question pruning pilot | 524559 | OCR | 1,000 generated answers | 7m20s |
| Pair interactions | 530759 | OCR | 50,000 conditions; 16,000 pair/depth records | 14m32s |
| Local/dispersed quartets | 530826 | No OCR | 122,000 conditions; 8,000 group/depth records | 31m28s |
| Four candidate policies | 530920 | No OCR | 114,830 conditions; 8,000 group/depth records | 30m37s |
| Same four policies, matched OCR | 531007 | OCR | 114,830 conditions; 8,000 group/depth records | 30m16s |
| Question and word policies + controls | 533941 | OCR | 181,200 conditions; 12,890 group/depth records | 44m14s |

All listed jobs completed with exit 0 and the reported checks passed. The
size-1-to-4 analysis is CPU reuse of quartet conditions, not another GPU study.

Main interaction work totals **582,860 condition evaluations** and **52,890
pair/group-by-depth records**. These are computational counts, not independent
samples: the interaction studies repeatedly use the **same 200 questions / 199
images**. The initial 20-question sample has disjoint question IDs from the 200;
it is not the confirmation set for the subsequent research.

Same-word eligibility covers 89 questions / 89 images. Every comparison with
that policy is restricted to those same images. All other semantic policies use
the 200-question population. Conditions shared by overlapping groups are reused.
There are no experiments on groups of size six or eight, additional VLLMs or
other benchmarks in the completed work.

## 4. Actual-answer baselines: infrastructure and reference performance

### Initial 20 questions

Full-model TextVQA score: **41.0%**. DivPrune+Random seeds 0/1/2:
**51.5%, 46.5%, 46.5%**. Mean inference approximately 128 ms full versus
123–125 ms pruned; allocated peaks 14.18 versus 13.76 GiB.
The sample is the first 20 official rows and is an execution check, not evidence
that pruning generally improves accuracy.

### Fixed random 200-question sample

| Method | Official TextVQA score | Mean inference ms/question | Peak allocated GiB |
|---|---:|---:|---:|
| Full, 576 patches | 56.10% | 134.34 | 14.245 |
| DivPrune, 284 throughout | 53.25% | 131.50 | 13.927 |
| DivPrune+Random, seed 0 | 51.25% | 134.48 | 13.811 |
| DivPrune+Random, seed 1 | 50.60% | 134.48 | 13.811 |
| DivPrune+Random, seed 2 | 52.40% | 132.89 | 13.811 |

The two-stage configuration retains 284 patches before boundary 20, then 38.
Its mean score is **51.42%**, 4.68 percentage points below full on this sample.
Individual answers were scored with the vendored evaluator and rechecked.
No convincing latency benefit was established in this small, instrumented,
short-answer benchmark. Loading-order/cache effects prevent interpreting faster
subsequent loads as a method benefit. The DivPrune-only control has a different
overall compute budget from the two-stage configuration.

These score results do not measure joint coding. The opposite ranking in the
first-20 sample illustrates why small execution tests should not support general
method claims. Three random seeds measure selection variability, not three
independent datasets.

Sources: [20-question results](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/textvqa20/RESULTS.md),
[200-question results](experiments/textvqa200/RESULTS.md).

## 5. What the interaction studies actually measure

At boundaries **0, 8, 16, 24 and 28** (before the corresponding decoder block),
run a full unpruned prefix, preserve text states and original RoPE positions,
retain a selected visual subset S, and run the suffix. No preceding DivPrune
is applied in these interaction studies. Let f(S) be the probability of the
fixed first token of an annotation-derived reference answer.

```text
Singleton gain:       I(i) = f({i}) - f(empty)
Group joint gain:     D(G) = f(G) - f(empty)
Additive excess:      E(G) = D(G) - sum_i I(i)
Pure order-n term:    H(S) = sum_{T subset S} (-1)^(|S|-|T|) f(T)
```

The original descriptive event requires every |I(i)| <1 probability point,
D(G)>5 points and E(G)>2 points. The stricter quartet event requires all
nonempty proper-subset gains below 1 point, joint gain >5 and H4>2 points.
The stricter event is an additional hypothesis; failure of it alone does not
invalidate singleton-versus-group complementarity.

**Probability points are not TextVQA accuracy.** A positive H4 is not synonymous
with a useful group or positive additive excess. Log-probability versions are
also recorded, but nonlinear transformation changes interaction values/signs.
No Shannon/PID information quantity is estimated.

At deep boundaries, preserved text states already contain earlier image evidence.
Thus an empty visual subset is not an image-free input run. A small measured
effect describes residual visual-token utility under this intervention, not a
proof that their representations contain no information.

## 6. Pair and initial quartet findings

### Pairs with OCR

Sixteen candidate pairs per question (eight adjacent, eight spatially separated).
Mean absolute pair interaction falls from **0.1857 pp at boundary 0** to
**0.0073 pp at boundary 28**. No pair passes the original low-individual/high-joint
event. An early selected example has J=+11.28 pp, but singleton gains +2.68 and
+6.95 pp; it is nonadditive without negligible individual utility.
These descriptive pair means are over records; do not substitute them for the
later equal-image-weighted estimates.

### Quartets without OCR and exact subset-size analysis

Eight quartets per question: four local 2x2, four dispersed; every one of their
16 subsets evaluated. No original or strict event observed. Within the same
quartets, mean joint gains at boundary 0 are:

| Size | Mean gain, equal image weights |
|---|---:|
| 1 | +0.439 pp |
| 2 | +0.831 pp |
| 3 | +1.216 pp |
| 4 | +1.574 pp |

Four times the singleton mean predicts +1.756 pp. Observed quartet excess is
**-0.182 pp**, exploratory 95% interval **[-0.429, +0.034] pp**. Larger groups
give larger gains, but average positive superadditivity is not established.

Some early groups have useful nonadditivity: joint >5 pp and excess >2 pp in
**21/1,600 quartets on 11/199 images**, without requiring small singleton gains.
Mean |H4| declines from **0.1859 pp** at 0 to **0.0098 pp** at 28; the paired
difference is -0.1761 pp, interval [-0.3115, -0.0774]. A few extremes dominate:
the largest 1% of early terms contribute 56.4% of summed |H4|.

Case 39315 has joint +12.36 pp, excess +7.77 pp and H4 +4.03 pp, but two
singleton gains exceed 1 pp and some proper subsets are useful. Conversely,
case 37927 has positive H4 +16.63 pp and **negative excess -43.77 pp**, illustrating
why interpreting H4 alone as beneficial synergy is invalid.

Post-hoc threshold sensitivity admitted a few events after relaxing singleton
limits; it did not change the original zero-event finding. The earlier pair
and quartet runs changed both OCR and groups, so their differences do not
isolate an OCR effect. That was addressed in the subsequent matched study.

Sources: [pairs](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/token_interactions/RESULTS.md),
[quartets](experiments/group_interactions/RESULTS.md),
[matched sizes and figures](experiments/group_interactions/analysis/README.md).

## 7. Candidate policy comparisons and matched OCR

Uniform, local, cosine-similar and cosine-diverse quartets were selected from
projected pre-decoder embeddings without using targets or intervention outcomes.
The OCR counterpart reuses all candidate IDs, examples, targets and thresholds.

| Boundary 0 policy | Gain without OCR | Gain with OCR | Excess with OCR |
|---|---:|---:|---:|
| Uniform | +1.578 pp | +1.375 pp | +0.037 pp |
| Local | +1.282 pp | +1.290 pp | -1.355 pp |
| Similar | +1.481 pp | +1.563 pp | -0.589 pp |
| Diverse | +4.628 pp | +4.294 pp | -1.378 pp |

With OCR, diverse-minus-uniform gain is **+2.919 pp**, paired interval
**[+1.432, +4.741] pp**. The early utility advantage survives restoring OCR,
while diverse mean excess is negative. No original/strict events occur in
either run. Early OCR/no-OCR gain-difference intervals include zero for all
four policies; this does not establish equivalence.

At boundary 8, diverse gain drops from +0.3718 without OCR to +0.0861 pp with
OCR, paired difference -0.2858 pp, interval [-0.5056, -0.0950]. OCR also changes
the empty baseline, so interpret changes as marginal effects, not total answer
quality. Full-model mean target-token probability is 18.682% without OCR and
18.220% with OCR; neither number is generated-answer accuracy.

Similarity is also associated with spatial proximity: mean Manhattan distance
9.46 patches versus 16.22 for uniform. Diverse groups average 15.72. Selection
differences are not geometry-controlled causal tests of similarity alone.

Sources: [no-OCR policies](experiments/representation_groups/RESULTS.md),
[matched OCR policies](experiments/representation_groups_ocr/RESULTS.md).

## 8. Question relevance and same-word candidates

Question policies use attention at decoder block 2 from question queries only,
excluding OCR/instructions as queries. Question-top uses rank bands 1–4 and
5–8; question-diverse selects diverse quartets within the top 64. Groups remain
fixed across depth. Selecting at block 2 and evaluating at boundary 0 is a
diagnostic procedure with selection cost, not zero-cost pre-decoder pruning.

Word groups use official Rosetta boxes transformed through verified square-pad
preprocessing. Two distinct quartets with four centers within one word box are
available for 89 questions. No answer-region matching or outcome filtering.

| Boundary 0 policy | Gain, all 200 questions | Excess, all 200 |
|---|---:|---:|
| Uniform | +1.375 pp | +0.037 pp |
| Diverse | +4.294 pp | -1.378 pp |
| Question top | **+5.785 pp** | **-4.711 pp** |
| Question diverse | **+5.054 pp** | **-2.042 pp** |

Question-top minus uniform gain: +4.410 pp, interval [+2.531, +6.596].
Question-diverse minus uniform: +3.679 pp, [+2.040, +5.644]. Both new policies
have negative mean excess with intervals below zero. We have not established
that question-top outperforms diversity through the reported uniform contrasts.

On the **matched 89-image subset**, same-word gain is +1.642 pp versus uniform
+1.535 pp; difference +0.107 pp, interval [-1.096, +1.436]. Its excess is
-0.054 pp, interval [-1.169, +0.914]. No clear same-word advantage is established.

| Boundary | Question-top gain (200) | Question-diverse gain (200) | Same-word gain (89) |
|---|---:|---:|---:|
| 0 | +5.7852 pp | +5.0537 pp | +1.6418 pp |
| 8 | -0.0389 pp | -0.0022 pp | -0.0585 pp |
| 16 | -0.0040 pp | +0.0124 pp | +0.0076 pp |
| 24 | -0.0045 pp | -0.0073 pp | -0.0054 pp |
| 28 | approximately 0 | -0.0038 pp | -0.0011 pp |

No large late mean group benefit appears. Compare same-word to other policies
only on its eligible subset, not directly to the all-200 columns.

## 9. The two positive events and why they are not semantic confirmation

Question-top at boundary 0 produces **2/400 flagged quartets**, both for question
38048, image `803e0332090b144f`: “What pages are they reading?”, reference `88 89`.
All other criteria/depths have zero original events; all strict events are zero.

| Rank band | Largest absolute singleton gain | Joint gain | Excess | H4 |
|---|---:|---:|---:|---:|
| 1–4 | 0.051 pp | +5.169 pp | +5.337 pp | +1.472 pp |
| 5–8 | 0.122 pp | +9.932 pp | +9.846 pp | +3.029 pp |

The case is reproducibly recorded and passes arithmetic checks, but:

- **The scored target is a boundary piece.** `88 89` encodes as
  `[29871,29947,29947,29871,29947,29929]`; token 29871 is `▁`, not a digit.
  The result establishes increased boundary-token probability, not recognition
  of either page number. Whether it predicts content improvement remains untested.
- **The two groups are on one image**, not two independent replications.
- **Each has three patches entirely in padding.** This prevents a direct
  interpretation as four parts of the printed answer. It does not make their
  contextualized embeddings information-free.
- **Proper subsets already have effects:** maxima 2.429 and 3.451 pp, so the
  stricter event fails. Singleton-versus-group complementarity and requiring all
  four members are distinct hypotheses.
- **Pure H4 changes sign on the log scale:** -1.017 and -0.913 nats. This does
  not invalidate the probability calculation; it limits a scale-independent story.

Across the whole sample, **41/200 targets start with standalone `▁`**. This is
a measurement audit, not proof that 20.5% of all scores are useless or wrong.
Question-top selects about **50.4% padding-centered patches**, versus 24.5%
for uniform and 26.9% for question-diverse. No attention-sink mechanism has
been demonstrated by that geometric observation.

Detailed cases, token IDs, subset conditions and geometry:
[semantic results](experiments/semantic_groups/RESULTS.md),
[target audit](experiments/semantic_groups/tokenization_audit.json).

## 10. How this relates to the paper

The source's first-target rule in
`third_party/information-horizon/llava/eval/llava_tokenizer.py:98–99` is
`tokenizer.encode(gt_label, add_special_tokens=False)[0]`, matching our extraction
rule. Our frozen targets and sample do not prove the exact frequency of marker
targets in the authors' experiments. Their chosen reference-answer construction
and full sample need a separate fidelity audit for exact replication claims.

**Important correction to earlier discussion:** the paper already includes
an alternative sequence-level evaluation in **Appendix 12 / Figure 14**. It
describes averaging reference-token probabilities along the generated sequence
and reports that the horizon persists. It also compares standalone and marginal
contribution measures. Therefore, saying the authors never considered sequence
metrics would be inaccurate. Its reported sequence definition is not the same
as joint sequence log-probability; exact conditioning/code still need verification.
[Paper v2, Appendix 12](https://arxiv.org/html/2512.07580v2#S12).

The imported information script also uses **2x2 windows**. Merely evaluating
four-token groups is not itself a new contribution; explicit interaction
decomposition, candidate comparisons and validity auditing are our extensions.

Current evidence neither refutes the empirical pruning benchmarks nor disproves
the horizon. A defensible critique is narrower: **how reliably does this
operational measure identify contribution to answer content, particularly when
the first target piece is a generic boundary?** A generic token could still be
a useful proxy, which must be tested rather than assumed false.

## 11. Evidence strength and unfinished work

| Statement | Current assessment |
|---|---|
| The local baseline and intervention harness run and pass recorded checks | Supported |
| Selection changes early first-token utility on this sample | Supported, exploratory |
| Some groups exhibit nonadditive probability effects | Supported under this intervention/scale |
| Larger groups generally rescue negligible singleton utility | Not established |
| Joint coding becomes important beyond the horizon | Not established |
| Same-word quartets beat matched random quartets | Not established |
| First-target token can be a content-free boundary piece | Verified tokenizer/target fact |
| Marker effects fail to predict answer content | Not yet tested |
| Padding explains the discovered effects mechanistically | Not established |
| The paper's global horizon or pruning conclusions are wrong | Not established |
| A new deployable pruning method improves accuracy/latency | Not developed or established |

Unfinished: matched FP16/FP32 controls, joint sequence/content-token scoring,
generated-answer checks for intervention groups, padding-matched ablations,
prediction/ranking validity against actual answers, new image-disjoint confirmation,
another model/dataset, and review of the paper's sequence implementation.
Full answers were generated for the pruning baselines only, not for group studies.
No larger-group, spatially balanced random pruning, or changed-background-context
experiment has been run. The user prioritizes the paper-style intervention;
context changes are optional extensions, not a prerequisite silently added here.

Confidence intervals in later analyses use 5,000 paired image-cluster bootstrap
resamples, equal image weights, and are **pointwise/exploratory**, without
multiplicity correction. They condition on candidates and do not measure FP16
error or sampling variation over alternative groups. Zero observed no-op error
does not bound numerical error in changed-coalition responses. Reusing images
for adaptive research decisions prevents describing these as held-out tests.

## 12. Resources and next decision

The five listed main interaction runs used about **2h31m07s of job walltime**
in total. Including the two answer baselines gives **2h40m59s**. These totals
exclude probes, failed/diagnostic jobs, setup, downloads, queueing and CPU analyses;
they are not a full project resource bill. Exclusive nodes can make more than
one physical GPU unavailable even when the model uses one.

Measured interaction suffix times range from 719 s (pairs) to 2,487 s (semantic
suite); recent measured allocated peaks are about 13.55–13.69 GiB. Baseline full
generation peaked at 14.25 GiB. PyTorch allocated memory excludes some driver
overhead and must not be called total VRAM consumption.

Current extrapolations for 1,000 questions: approximately 2.5 h for a four-policy
quartet run or 3.7 h for the semantic suite, assuming similar eligibility and
prompt lengths. Full-answer scoring and FP32 have not been timed; these estimates
must not be reused for those proposed experiments.

**Recommended direction:** test measurement validity before expanding the search
for more exceptional groups. Use the current data for calibration and the two
events as diagnostic examples, alongside outcome-blind controls. Preserve the
official first-token metric, add a clearly labelled answer-content/sequence and
generation comparison, and verify conditioning against the paper's Appendix 12.
Then freeze the question, selection policies and analysis, and confirm on new
image-disjoint data. Decide whether the metric tracks content, fails for specific
target types, or changes local rankings while preserving the global depth trend.

A reasonable provisional framing is **“Visual-token contribution: interaction
effects and the validity of first-token measurements.”** This accommodates both
positive and negative outcomes without promising a mechanism or a new pruner.

For the 15-minute presentation, prioritize: question/protocol (3 min), verified
baseline (1 min), matched candidate/depth findings (4 min), the tokenizer/padding
case (3 min), limitations and completed validation if available (3 min), final
assessment (1 min). Keep scheduler troubleshooting and exhaustive tables in backup.

## 13. Deliverables and provenance

Versionable material includes protocols, manifests, scripts/PBS jobs, data download
guides, reports, compact analysis exports, cases and plots. Heavy datasets, weights,
environments and full raw outputs remain under Git-ignored `artifacts/` and need
separate retention for reproducibility. Uncommitted files are not automatically
available in the collaborator's clone. No commit or push was performed by the agent.

See [README.md](README.md) for experiment entry points and the English
[data download guide](experiments/textvqa20/DATA_DOWNLOAD.md). Machine-readable
scope/count verification and source hashes for this review are recorded in
[PROJECT_REVIEW_2026-11-16.json](PROJECT_REVIEW_2026-11-16.json).
