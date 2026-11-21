# Joint visual-token contributions across decoder depth

Research plan, 2026-11-15. Presentation: 2026-12-01, 15 minutes, two contributors.
This is a proposed research protocol, not a record of completed experiments.

## Objective and scope

Research question: **Can visual-token groups have useful joint effects on an
answer when their members have negligible isolated effects, and does the depth
at which this utility disappears depend on group size and context?**

The environment, imported source and TextVQA pipeline are established. The
20-question baseline and completed 200-question pilot are infrastructure and
reference results, not evidence of synergy. Their accuracy ordering cannot
identify the mechanism behind a pruning loss. Reproducing all paper experiments
is not the project objective. Start with one model, LLaVA-1.5-7B, and TextVQA;
prioritize a defensible mechanistic analysis over a new pruning algorithm.

## What is actually being extended

The [reference paper, Section 3.2](https://arxiv.org/html/2512.07580v2#S3.SS2)
uses a retained singleton versus an empty visual set, evaluated on the first
answer token. This is different from deleting one token from the full sequence.
In the imported implementation,
`third_party/information-horizon/scripts/v1_5/cal_info/textvqa.sh` sets `size=2`:
its analysis units are already 2x2 patch windows. Keeping a group alone is
therefore not sufficient novelty. The new contribution should measure
**departures from additive singleton predictions**, context dependence, and
depth dependence, including interactions within those existing four-token units.

At a late-layer intervention, text hidden states have already processed the
image in earlier layers. An empty residual visual set is not an image-free
model. Low residual visual utility can reflect migration into text states.
Likewise, a token at a deep layer is an image-conditioned representation, not
just its original image patch. Spatial coordinates identify token origins.

## Operational definition

For one image/question and a fixed reference first-answer token y, run the
unmodified prefix to a chosen decoder boundary k. Freeze all visual and text
states at that boundary. Let V be the visual indices and define:

    f_k(S) = probability of y after retaining visual subset S at boundary k,
             keeping all boundary text states fixed and executing the suffix.
    I_k(S) = f_k(S) - f_k(empty)

Use probability differences as the primary measure to stay directly comparable
to the original definition. Also record target log-probabilities, entropy and
full-vs-perturbed distribution changes. Interactions depend on output scale;
confirm key cases on log-probabilities instead of treating a probability-scale
interaction as an invariant information quantity.

For a pair:

    J_k(i,j) = f_k({i,j}) - f_k({i}) - f_k({j}) + f_k(empty)

Example: f(empty)=0.10, f(i)=0.11, f(j)=0.11, f(i,j)=0.45 gives
I(i)=I(j)=0.01 and J=0.33. This is a clear operational example of low isolated
contributions and a large positive joint effect. It is a hypothetical sanity
check, not an observed project result.

For a group G:

    E_k(G) = I_k(G) - sum over i in G of I_k({i})

For groups larger than two, E includes interactions of multiple orders; it is
not a pure four-way effect. For a few quartets, evaluate all 16 subsets and use
inclusion-exclusion to isolate the fourth-order term:

    H_k(G) = sum over S subset of G of (-1)^(|G|-|S|) f_k(S)

For context C disjoint from i,j:

    J_k(i,j | C) = f_k(C+i+j) - f_k(C+i) - f_k(C+j) + f_k(C)

Test empty context first, then a full-complement context on selected cases.
This distinction matters: a pair can be complementary in isolation but
replaceable when other tokens are present.

Deletion is a separate necessity test:

    D_k(G) = f_k(V) - f_k(V without G)

A large joint deletion loss with tiny individual deletion losses can arise
because the tokens substitute for one another. Do not automatically call it
synergy. For a pair, the deletion loss excess D(ij)-D(i)-D(j) equals
-J(i,j | V without {i,j}), not the empty-context interaction above.

Use the terms **functional interaction**, **complementarity** and **residual
causal utility under the chosen intervention**. Do not claim Shannon mutual
information, PID synergy, or a complete identification of what is encoded.
[Williams and Beer](https://arxiv.org/abs/1004.2515) distinguish redundancy and
synergy at the distribution level; a single-example probability ablation is a
different object. [Archipelago](https://arxiv.org/abs/2006.10965) is a useful
reference for functional interaction attribution.

## Hypotheses and possible outcomes

H1: Some candidate pairs have small absolute isolated I scores but substantial
positive J. Evaluate low information by absolute magnitude: a strongly negative
score is inhibitory, not negligible.

H2: Group residual utility and positive interaction persist deeper than the
isolated effects for some questions. Do not assume layer 20 is beyond the
horizon for this task or intervention. Measure a depth profile.

H3: Group geometry matters: adjacent pairs differ from spatially separated pairs
at the same group size and matched isolated-score range.

A useful null result is also possible: singleton and group effects disappear
together, or apparent interactions are driven by OCR prompts, position changes,
probability scale or extremely destructive interventions. Such a result narrows
the interpretation of the horizon and is a valid analysis contribution.

## Minimal experiment

### Data and split

Use 20 questions from the existing 200-question pilot for implementation and
calibration. Lock the selection and group-generation seeds before inspecting
interaction values. For confirmation, select approximately 80 questions from
the remaining validation data, excluding all images used for calibration and,
preferably, all images in the existing pilot/smoke test. Save native question
IDs, image hashes and prompts. This is an internal calibration/confirmation
split within TextVQA validation, not a new official test benchmark.

Do not select only questions the full model answers correctly. Report all
examples; correctly answered and visually dependent subsets can be additional
predeclared breakdowns. Choose a reference answer by a deterministic annotation
rule (most frequent normalized answer, documented tie-break), never whichever
answer a tested pruning condition makes easiest. Use the identical target for
all subsets/layers of the example.

### Layers and groups

Initial decoder boundaries: k in {0,8,16,24,28}, with k meaning **before decoder
layer k** and k=0 at the projected visual embeddings. This brackets early and
late processing without a complete depth sweep. Refine around a transition
only on calibration data, then freeze confirmation layers.

Begin without DivPrune or any earlier pruning: study the original 576-token
representation. An early selection would change the representation being
analyzed. Once the effect is characterized, repeat selected measurements after
the existing DivPrune first stage to connect analysis to the practical pipeline.

Per example, preselect 16 candidate pairs: eight adjacent, eight spatially
separated, using fixed seeds. Avoid excessive reuse of the same token. This is
a sampled interaction study, not an exhaustive search over all 165,600 pairs.
Keep pair identities fixed across layers. Matching by isolated-score bins is a
secondary comparison after scoring; keep all original candidates in the export.

For each example/layer compute empty, full, all distinct participating
singletons and all candidate pairs. At most 32 singletons + 16 pairs + 2 controls
= 50 configurations. Screen on 20 examples x 5 boundaries: at most 5,000 scored
forwards. If justified, confirm on 80 examples x 2 frozen boundaries: at most
8,000 further forwards. A forward only predicts the first output token, not a
complete generated answer. Cache identical subsets and shared prefix states.

Then examine a small number of 2x2 quartets on calibration examples, including
all 16 subsets. Do not infer absence of higher-order effects from a pair-only
negative result. Large exhaustive coalitions are out of scope.

### Mandatory controls

1. **Full and empty residual visual sets** at every selected boundary. Keep
   full visual input through the prefix in all coalitions of a given experiment.
2. **Same-size random geometry controls.** Bigger groups can carry more signal
   without being nonadditive; compare measured f(G) against both additive
   prediction and random groups of equal size.
3. **Position policy.** Preserve original RoPE position IDs of surviving tokens
   and text states for the primary intervention. On a small subset, compare
   compacted positions. Reindexing changes positions as well as token content.
4. **Text-state context.** State explicitly that deep text states already carry
   image/OCR-derived information. This is conditional residual utility.
5. **OCR side channel.** Keep original OCR prompts for comparability, then repeat
   a preselected small subset without reference OCR, matched within each prompt
   condition. An OCR-rich prompt can hide dependence on visual tokens. Do not
   pool the two prompt conditions as if they were identical inputs.
6. **Target sensitivity.** First-token probability is deliberately cheap but
   can miss distinctions late in a word or multiword answer. On selected cases,
   verify complete-answer likelihood and generated-answer TextVQA score.
7. **Perturbation sensitivity.** On key cases, compare hard deletion with a
   fixed-length attention-blocking intervention using identical positions;
   zero embeddings alone do not guarantee a token is ignored by attention.
   Empty/one-token contexts are far from normal inference and should be treated
   as stress tests, not automatic proofs of natural computation.
8. **Numerical/implementation controls.** Float32 softmax/log-softmax over FP16
   logits, repeat identical conditions, and validate a few effects under a
   higher-precision configuration if feasible. Derive practical epsilon/delta
   thresholds on calibration data and freeze them before confirmation.

A practical event definition is abs(I(i))<epsilon and abs(I(j))<epsilon,
I(ij)>delta and J(ij)>delta_J. Report continuous values as well as event rates.
Thresholds must exceed observed numerical variation and be chosen for meaningful
answer-probability changes; do not choose them to maximize discoveries.

## Implementation requirements

Build a separate `experiments/token_interactions/` analysis harness rather than
repurposing the existing benchmark outputs as information measurements. Avoid
upstream global SIZE/X/Y paths and ground-truth pickle assumptions. Load model
weights once per job and execute many interventions while keeping provenance.

- Snapshot the **same unmodified prefix** for all coalitions at boundary k.
  Clone tensors as needed to prevent in-place contamination. Never recycle KV
  caches from an unmodified suffix into a perturbed condition.
- Retain all text tokens; explicitly slice visual indices, masks and positions.
  Check original visual offset/length from actual inputs. Run the suffix without
  autoregressive cache for the primary first-token probe.
- A no-op/full-set intervention must reproduce unmodified logits to documented
  tolerance. A cached-prefix run must match an uncached end-to-end intervention.
  Verify empty, singleton, pair and quartet counts at the actual suffix layers.
- For complete-answer teacher forcing, build prefill under the intervention and
  then supply the same answer-prefix tokens through the intervened cache. Feeding
  all answer tokens through an unmodified prefix before a late intervention
  would leak visual evidence into those answer states.
- Save probability and log-probability, group members and origins, context set,
  boundary, position/mask policy, target token IDs, prompt/OCR condition, seed,
  model revisions, source hash, timings and memory. Flush records incrementally.
- Reuse the validated PBS/H100 exclusive-allocation path for now. Do not spend
  project time debugging cluster-wide GPU isolation; record that limitation.

## Analysis and deliverables

Main figures:

1. Singleton, pair/group and full-set residual utility across depth, with image-
   clustered uncertainty. Show signed effects and absolute magnitudes separately.
2. Observed group effect versus additive singleton prediction, per depth; mark
   low-isolated/high-joint cases. Show adjacent and separated pairs separately.
3. Two or three examples: original image, token-origin overlays, target answers,
   probability changes and position/OCR sensitivity controls.

Aggregate within question/image before inference about prevalence. Bootstrap
images rather than treating thousands of pairs as independent samples. State
how many eligible pairs/images there are at each depth. Average signed
interactions can cancel; report distributions and robust summaries. If screening
many candidates, use held-out confirmation or an explicit multiple-comparison
procedure rather than presenting the largest observed effect as typical.

Do not report a single new 'group information horizon' without a declared
utility threshold and persistence criterion. Use depth profiles first. A small
f(V)-f(empty) supports little net residual need for the full visual set, but does
not mathematically rule out useful subsets whose effects cancel in V.

## Optional pruning extension: gated on the analysis

If interactions replicate, compare keeping/removing pairs or quartets against
independent selection. Use the same intervention depth and retained token count,
e.g. preserve the existing DivPrune 284-token prefix and compare second-stage
selectors at boundary 20 keeping exactly 38 tokens. Freeze a disjoint grouping
and explicit singleton-fill rule for incomplete groups. Compare to uniform
random, the existing pipeline and a spatial control with matched seeds/budget.

Ground-truth-conditioned interaction scores are an **oracle diagnostic**, not
a deployable pruning method. A practical selector must use features available
before knowing the answer, e.g. a geometric grouping rule motivated by the
measured pattern, with hyperparameters fixed on calibration data. Charge all
extra scoring/clustering passes to runtime. A slower but insightful oracle is
acceptable as analysis, not as an inference acceleration claim.

Uniform versus spatially balanced random alone does not establish joint coding.
Do not make that the main experiment unless the interaction analysis explains
why preserving specific groups should help. A pruning improvement is optional;
a validated limitation of additive information estimates is sufficient.

## Literature positioning

Beyond the source paper, read these selectively before making novelty claims:

- [Archipelago](https://arxiv.org/abs/2006.10965): explicit functional feature interactions.
- [Williams and Beer](https://arxiv.org/abs/1004.2515): distinguish information-theoretic redundancy and synergy.
- [QViD](https://arxiv.org/abs/2610.33215): query-vision attention interaction decomposition; distinguish this from coalition effects on an answer.
- [MSDG-Prune](https://arxiv.org/abs/2609.36916): grouping using representation dynamics; grouping alone is not the proposed novelty.
- [SIEVE](https://arxiv.org/abs/2608.10489): visual information absorption into text and residual utility.

These papers establish relevant neighboring work, not a completed novelty audit
or a requirement to reproduce their benchmarks. Avoid a 'first-ever' claim.

## Work allocation and schedule

| Dates | Contributor A | Contributor B | Checkpoint |
|---|---|---|---|
| Nov 15–18 | Implement coalition intervention and caching | Freeze splits/groups, metrics and literature positioning; independently check masks/positions | No-op/caching checks and 5-example probe |
| Nov 19–22 | Run 20-question depth/interaction study | Validate scores, OCR/position controls and initial plots | Decide whether effects survive controls |
| Nov 23–26 | Run frozen held-out confirmation | Paired/image-clustered analysis and case visualizations | Main claim supported or bounded null result |
| Nov 27–28 | Optional small pruning experiment only if justified | Write results/limitations and finalize figures | Freeze experiments |
| Nov 29–30 | Joint rehearsal | Joint rehearsal | 15-minute presentation ready |

First runtime calibration: five examples, two boundaries, four pairs. Measure
load, prefix and suffix times separately and project the full configuration count.
The previous 134 ms/generated answer is not a valid per-intervention cost estimate;
coalition sizes, caching and first-token-only scoring have different costs.
Use this measurement to size PBS jobs, not a speculative GPU-hour promise.

Suggested talk: 2 minutes question/baseline limits, 3 minutes intervention and
interaction definition, 5 minutes results, 3 minutes controls/interpretation,
2 minutes implications and optional pruning. Minimum successful project: one
validated harness, one fixed sample, depth-resolved interaction measurements,
size/position/OCR controls and an honest conclusion. No need to reproduce the
paper's entire experimental suite or deliver a new state-of-the-art method.

## Immediate next action

Implement and validate the five-example coalition probe before launching another
large benchmark. First prove that the intervention is correct and the proposed
interaction measure can distinguish additive, complementary and substitutable
toy response functions. Then run the real model on small fixed candidate groups.
No new GPU experiment has been launched by writing this plan.
