# PruKen

Advanced Computer Vision course project studying visual token pruning and the
information horizon in vision-language models.

## Research question

The [window interaction experiment](experiments/window_interactions/PROTOCOL.md) treats each 2×2 window of visual patches as one
unit and combines 2, 4 or 8 windows (8, 16 or 32 patches). Does the benefit
of combining windows fade earlier in the decoder than the task utility of
the individual windows?

| Evidence from the completed patch-level studies | Implication for the window experiment |
|---|---|
| Across groups of 1–4 patches, mean first-token probability gain grew with group size at layer 0. Quartets gained 1.57 percentage points against an additive prediction of 1.76. The average gains were already small at layer 8. | Measure both group utility and its excess over the sum of individual window contributions. Sample early layers more densely. |
| On 200 fresh images, choosing a quartet using score-weighted answer variants improved generated TextVQA score by 5.85 percentage points over first-token selection at layer 0 (paired 95% interval 2.85 to 9.30). | Use the metric comparison to motivate the readout and also evaluate generated answers. |
| On 20 previously explored images, 8 of 120 quartets improved the generated score at layer 0 while no singleton improved it. The events occurred on four images and seven persisted in a targeted FP32 check. | Test whether complementarity also occurs **between windows**, and report how many independent images exhibit it. |

### Results and figures

| Study | Evidence to inspect |
|---|---|
| Group size and decoder depth | [Size–depth figure](experiments/group_interactions/analysis/size_depth.png) · [Matched subset analysis and data](experiments/group_interactions/analysis/README.md) |
| Choice of measurement on new images | [Primary comparison and depth figure](experiments/measurement_confirmation/results200/oracle_comparison.png) · [Results and paired interval](experiments/measurement_confirmation/RESULTS.md) · [Ablations and precision checks](experiments/measurement_confirmation/STUDY_SUMMARY.md) |
| Simple sequence criterion on 336 new images | [Prespecified comparison](experiments/simple_criterion/PROTOCOL.md) · [Results and per-image choices](experiments/simple_criterion/RESULTS.md) |
| Sequence criterion at paper pruning budgets | [K3/72 primary outcome and budget contrasts](experiments/criterion_budget/results/RESULTS.md) · [Budget–depth figure](experiments/criterion_budget/results/budget_depth.pdf) |
| Capitalization, first token and sequence | [Exploratory K0 breakdown](experiments/simple_criterion/components/summary.json) · [Prospective K3/72 results on 384 new images](experiments/first_token_case/results/RESULTS.md) |
| OCR and the sequence advantage at K3/72 | [Paired results on 384 images](experiments/criterion_ocr/results/RESULTS.md) · [Protocol](experiments/criterion_ocr/PROTOCOL.md) |
| Predicting pruning harm at a fixed patch budget | [CPU pilot protocol](experiments/pruning_risk/PROTOCOL.md) · [Holdout results](experiments/pruning_risk/summary.json) |
| How selector utility changes with depth | [TextVQA results from K3 to K24](experiments/criterion_depth/results/RESULTS.md) |
| Transfer of the sequence criterion to VQAv2 | [400-image confirmation](experiments/vqav2/results/main/RESULTS.md) · [50-image pilot](experiments/vqav2/results/pilot/RESULTS.md) |
| Digit and EOS contributions on VQAv2 | [Paired comparison on 36 single-digit answers](experiments/vqav2/digit_prefix/results/RESULTS.md) |
| Complementarity in generated answers | [Pilot design](experiments/joint_coding/PROTOCOL.md) · [Minimal successful subsets](experiments/joint_coding/case_followup/ORIGINAL_FINDINGS.md) · [FP32 comparison](experiments/joint_coding/case_followup/results/comparison.json) |
| Deleting quartets with visual context | [V100 pilot outcomes](experiments/contextual_removal/RESULTS.md) · [Frozen protocol](experiments/contextual_removal/PROTOCOL.md) |

The horizon for interactions between 2×2 windows remains an open question.
The Italian [experiment inventory](EXPERIMENTS_SUMMARY.md) also describes earlier exploratory work.
The links above lead to results that can be inspected without GPU access.
Inference requires the model, images and OCR assets described in the baseline setup.

## Official baseline

The official Information-Horizon implementation is vendored in
[`third_party/information-horizon/`](third_party/information-horizon/), pinned to
commit [`75909b2`](https://github.com/YahongWang1/Information-Horizon/commit/75909b2936a13d7214e83514f0bc0cb9cc91139e).

See [UPSTREAM.md](UPSTREAM.md) for the exact version, import details and license.
The upstream [README](third_party/information-horizon/README.md) contains the
original preparation and evaluation instructions.

## Working with the imported code

The original instructions assume the upstream directory is the working directory.
From the PruKen repository root, use:

```bash
cd third_party/information-horizon
```

Before running evaluations on the UniTN HPC cluster, configure the environment,
model and dataset locations. The upstream shell scripts contain absolute paths
that need to be adapted to the cluster. The first TextVQA GPU baseline is validated; see
[`RESULTS.md`](experiments/textvqa20/RESULTS.md).

The first milestone is complete: the full model and DivPrune + Random were run
on 20 TextVQA examples, recording outputs, runtime and memory usage.

## TextVQA smoke-test baseline

See [`experiments/textvqa20/README.md`](experiments/textvqa20/README.md) for the
20-example protocol, environment setup, PBS submission, provenance and runtime
checks. The sample IDs and original OCR prompts are recorded in
[`subset.json`](experiments/textvqa20/subset.json). Large assets and run artifacts
are kept locally under `artifacts/` (ignored by Git).

For step-by-step checkpoint and dataset downloads, see the
[Data download guide](experiments/textvqa20/DATA_DOWNLOAD.md).

The [versioned baseline evidence](experiments/textvqa20/results/2026-11-13/README.md)
includes all 80 answers, individual measurements and provenance; no model weights
or image files are included.

## TextVQA-200 pilot

The [200-question pilot](experiments/textvqa200/README.md) uses a fixed random
sample to compare the full model, DivPrune alone and DivPrune + Random with
three seeds. It has separate data and outputs from the verified 20-question
baseline. See the pilot guide for preparation, PBS submission and validation.

The [verified pilot results](experiments/textvqa200/RESULTS.md) are available:
1,000 answers across five runs on 200 questions, completed on 2026-11-15.
