# Four candidate criteria with the official reference OCR prompt

Completed and independently audited. See [RESULTS.md](RESULTS.md) for the
four-criterion depth comparison and matched OCR/no-OCR analysis.

Matched OCR counterpart of the completed no-OCR run `530920`. Reuse its exact
200 questions (199 images), annotation-derived target answers, candidate patch
IDs, two quartets per criterion, thresholds and boundaries **0, 8, 16, 24, 28**.
Criteria: uniform, local 2x2, cosine-similar, cosine-diverse. Candidates were
selected from image-only projected pre-decoder embeddings and are not recomputed.

## Controlled change

Restore each question's **exact original three-line prompt**, including
`Reference OCR token: ...`, from the official
`llava_textvqa_val_v051_ocr.jsonl` source. Validate the source hash and all 200
source indices/image IDs. Compare every example field except `prompt` to the
versioned manifest from the completed run. Preserve all original OCR strings,
including recognition mistakes. No OCR engine, correction or extra annotation
is introduced. OCR may supply text relevant to the answer; this is part of the
official prompting condition and must be considered when interpreting effects.

Same LLaVA-1.5-7B/CLIP revisions, FP16 without quantization, FlashAttention,
FP32 softmax/log-softmax, original RoPE position policy, offset 35, 576 patches,
full unpruned prefix and fixed text states at each intervention. The longer
prompt naturally changes post-image text positions and hidden states. The
retained visual subset alone changes within each question/layer experiment.
Score every subset of each quartet, first target-answer token, against the
empty visual set; record additive excess and exact interaction orders 2–4.
No extra background-token context or full-answer metric is introduced.

This aligns the **OCR prompt** with the imported official LLaVA-1.5 information
script (`scripts/v1_5/cal_info/textvqa.sh`). It is not an exact replication of
all official experiments: candidate policies, sampled questions/depths and
explicit interaction decomposition are the project's research extensions.

## Preparation and execution

```bash
module load Python/3.11.3-GCCcore-12.3.0
python3 experiments/representation_groups_ocr/test_prepare.py
python3 experiments/representation_groups_ocr/prepare.py
qsub experiments/representation_groups_ocr/probe.pbs
qsub -W depend=afterok:PROBE_JOB_ID experiments/representation_groups_ocr/explore.pbs
```

Preparation is CPU-only and refuses to replace a different manifest. It requires
the existing official question file under `artifacts/`, the versioned no-OCR
manifest/config and the [existing model/image assets](../textvqa20/DATA_DOWNLOAD.md).
No downloads or inference-environment changes are required.

The probe scores five questions, one group per criterion, boundaries 0/24 and
checks full-retention/uncached suffix results for every subset size 0–4. The
main job is released only after the entire probe, audit and summary pass.
Both use a single H100 selected by the existing exclusive-node GPU guard.
Main count: **114,830 unique conditions**, **8,000 quartet/depth records** and
1,000 full-retention checks, matching no-OCR coalition identities exactly.
Shared coalitions are evaluated only once. Budget: two hours; expected runtime
roughly 30–45 minutes based on the previous 30m37s run and longer OCR prompts.

Outputs:

```text
artifacts/representation-groups-ocr-probe-JOBID/
artifacts/representation-groups-ocr-explore-JOBID/
```

Each job saves its manifest, source copies, Git diff/HEAD, environment, GPU report,
raw conditions, group effects, checks, timing, memory, completion, audit and summary.
Previous selection timings remain provenance in the manifest and must not be
counted as selection performed in this OCR run. Suffix warm-up is excluded from
condition latency. Model load is reported separately.

## Matched analysis

Compare criteria and OCR/no-OCR using equal-image weights, averaging repeats and
questions within each image, with paired image-cluster resampling. Keep targets,
thresholds and all candidate IDs fixed. Verify matching coalitions and target
token IDs before computing differences. Report baseline full/empty target
probabilities as well as joint gain, additive excess, H4 and event frequencies:
OCR can change the available textual evidence and the visual marginal effect.
Bootstrap intervals are exploratory and pointwise; this uses previously explored
images and is not held-out confirmation. Four-way terms remain response-scale
dependent and potentially sensitive to FP16 cancellation.

No commit or push is performed. See [STATUS.md](STATUS.md) for submitted jobs.
