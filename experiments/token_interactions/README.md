# Visual-token pair interactions

This experiment measures nonadditivity of **retained-token** effects across decoder
depth. It implements the first stage of [RESEARCH_PLAN.md](../../RESEARCH_PLAN.md).
It is distinct from the existing pruning accuracy benchmarks. See
[STATUS.md](STATUS.md) for job history and [RESULTS.md](RESULTS.md) for the
completed 200-question exploration, its audit and limitations.

## Frozen exploratory protocol

- Reuse the 200-question / 199-image pilot sample, without filtering by answers
  or pruning outcomes. Question/image IDs and prompts are fixed in `manifest.json`.
- Model: LLaVA-1.5-7B with the existing pinned CLIP checkpoint; FP16, no quantization,
  FlashAttention 2.5.9.post1. Probabilities and log-probabilities are computed in FP32.
- Keep the supplied OCR prompt and `vicuna_v1` template. The reference answer is
  the most frequent official-normalized annotation answer, with lexical tie-break.
  Score its first tokenizer token, identically in every condition. All target IDs
  are exported; no generated/model-favored reference answers are selected.
- Preselect 16 pairs per question: 8 Manhattan-distance-1 patch neighbors and 8
  pairs separated by at least 12 Manhattan grid steps. No token is reused within
  that question's 16 pairs. Use stable per-question random seeds and keep pairs
  fixed across boundaries. The coordinates are the original 24x24 patch grid.
- Boundaries: before decoder layers 0, 8, 16, 24 and 28. Layer 0 is after visual
  projection. No earlier pruning is applied: the initial representation has 576
  visual tokens. This does not assume layer 24 is beyond the actual horizon.
- At each boundary, compute empty/full controls, the 32 participating singleton
  conditions, and 16 pairs: 50 configurations. Total: 50,000 scored suffix forwards
  and 16,000 pair records for the 200-question run.
- Technical probe: first five questions, boundaries 0/24, first two pairs of each
  geometry: 140 conditions and 40 pair records. These five remain part of exploration;
  they are not an independent confirmation sample.

For the fixed first-answer token y, let f(S) be P(y) with retained visual set S.
Then I(i)=f(i)-f(empty), joint gain=f(ij)-f(empty), and
J(i,j)=f(ij)-f(i)-f(j)+f(empty). J is a functional interaction on the probability
scale; it is not a Shannon information or PID synergy estimate. Signed and
absolute values and corresponding log-probability interactions are retained.

A descriptive event is abs(I(i))<0.01, abs(I(j))<0.01, joint gain>0.05 and J>0.02.
These probability-point thresholds were fixed before observing interaction outputs.
Continuous measurements are primary; event counts are not significance tests.
Do not tune thresholds to maximize discoveries. A higher-order effect can exist
without pairwise effects; this experiment does not test all higher-order coalitions.

## Intervention and validation

Prepare the image/prompt once, then run the full unmodified prefix to boundary k.
A hook captures the hidden states *before layer k* and stops the prefix. Every
condition clones and slices that same captured state, preserving all text states
and the original RoPE position IDs. Execute the remaining layers directly, with
no KV cache, then the original final norm and language head. Removed tokens have
no rows in the suffix. Empty visual sets still contain the original text tokens.

All coalition text states have already seen the image in the prefix (except at
k=0), and OCR text is present. Results quantify **residual visual utility conditional
on that text state**, not the absence of all image information. Reusing the prefix
is an optimization that must pass the uncached reference checks.

At every example/boundary, retaining all tokens must reproduce unmodified logits.
The probe also independently executes a pair intervention with decoder prehooks
in an uncached end-to-end forward and compares it with the captured-prefix suffix;
it repeats that pair to check stability. Maximum allowed absolute logit difference
is 0.0625 and target-probability difference 0.002. Actual errors are exported; these
are fixed implementation tolerances, not thresholds used to discover interactions.
Visual marker offset 35, patch count 576 and every suffix sequence length are checked.

Each boundary executes a full suffix warm-up before recording condition timing.
All comparisons run with identical attention implementation and precision. GPU
synchronization surrounds suffix timers; prefix time is recorded separately. The
initial model load, unmodified reference and validation passes are not included
in condition times. Full-vocabulary projections and Python instrumentation are
part of measured suffix work. Compare these costs as analysis costs, not pruning
acceleration. No full answers are generated in this experiment.

## Preparation and CPU checks

From the repository root, with the existing TextVQA/model assets and venv ready:

```bash
source /etc/profile.d/modules.sh
module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
.venv/bin/python experiments/token_interactions/prepare.py
python3 experiments/token_interactions/test_protocol.py
```

Preparation refuses a different existing manifest. Pair identities and thresholds
are not generated during scoring. The manifest is versionable; model/image assets
stay under Git-ignored `artifacts/`. Tests exercise additive, complementary and
substitutable toy responses, pair geometry/reproducibility, and position slicing.

## PBS execution

```bash
qsub experiments/token_interactions/probe.pbs
```

Use `explore.pbs` only after `probe` produces `complete.json` with status `passed`
and all its checks are inspected:

```bash
qsub experiments/token_interactions/explore.pbs
```

Both jobs request one H100 and exclusive node placement with the validated
`textvqa200/gpu_guard.py`. This reserves the node although only one GPU is used.
No host is pinned. Limits: probe 30 minutes, exploration two hours. Model and
intervention failures terminate the job; no automatic retry is performed.

Output paths: `artifacts/interactions-probe-JOBID/results/` or
`artifacts/interactions-explore-JOBID/results/`. The job root includes source
snapshots, environment freeze, original project HEAD/diff and GPU report.

- `config.json`: measured environment, scoring/intervention settings and manifest hash.
- `conditions.jsonl`: f(S), log f(S), entropy, first-token argmax, target IDs,
  selected visual tokens, prompt, latency, prefix time and allocator peaks.
- `pairs.jsonl`: isolated gains, joint gain, interaction, geometry, group members,
  full/empty references, and fixed-threshold flag.
- `validations.json`: every full-vs-unmodified check and probe comparisons.
- `progress.json`: completed question/boundary units and record counts.
- `complete.json`: written only after the full requested run succeeds.
- `summary.json`: descriptive aggregates, written by the summarizer; exploration
  runs it automatically. It can also summarize the probe:

```bash
python3 experiments/token_interactions/summarize.py artifacts/interactions-probe-JOBID/results
```

Output directories cannot be overwritten. JSONL is flushed after each completed
question/boundary. An incomplete JSONL or progress file is not a successful run.

## Interpretation and next steps

Inspect isolated effects versus pair effects and adjacent versus separated groups
across depth. Aggregated pair records are correlated within question/image. The
summarizer reports image-level means as well as raw pair averages, without claiming
confidence intervals or discoveries from a naive pairwise test. Confirmation
requires a frozen protocol on 500–1,000 new, image-disjoint examples if resources
and schedule allow. This harness currently implements only the 200-example
exploration, not an independent confirmation run.

Before making a mechanistic claim, add predefined no-OCR controls, position/mask
sensitivity, larger groups, and selected complete-answer checks as described in
the research plan. An extreme keep-only-two-token intervention can be out of
distribution. Pair findings do not automatically justify group-aware pruning.
Full target-conditioned group selection would be an oracle, not a deployable
selector. Do not interpret the baseline pruning scores as evidence of interactions.

TextVQA attribution: Singh et al., *Towards VQA Models That Can Read* (2019),
[TextVQA](https://textvqa.org/dataset/), CC BY 4.0. Prompts are from the official
LLaVA evaluation package. Imported source/license/attributions are preserved;
this experiment adds a separate harness without upstream edits.

Completed runs can be audited independently with the standard library:

```bash
python3 experiments/token_interactions/verify.py artifacts/interactions-explore-JOBID/results
```
