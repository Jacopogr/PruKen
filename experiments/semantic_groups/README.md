# Question relevance and same-word quartet candidates

Completed and independently audited: [RESULTS.md](RESULTS.md) reports matched
comparisons, depth profiles and a newly identified first-target-piece limitation.

Keep the paper-style retain-only intervention, original OCR prompts, first
reference-answer-token measurement, FP16/FlashAttention, no quantization, original
RoPE positions, same 200 TextVQA questions and boundaries **0, 8, 16, 24, 28**.
Reuse all eight baseline groups per question from OCR run `531007` (uniform,
local, similar, diverse). Add two quartets per question-based policy and two
same-word quartets only where predefined geometry eligibility permits.

## Fixed new policies

- **question_top**: mean attention from question-text queries to visual keys,
  averaged over all heads at decoder block index 2 (the third block). First
  quartet is ranks 1–4, second ranks 5–8. Ties use patch index. These are two
  specified rank bands, not independent random repetitions.
- **question_diverse**: same scores, restrict to the top 64 patches. Start with
  the highest-ranked available patch, then greedy max-min cosine distance using
  projected pre-decoder visual embeddings. The second quartet excludes members
  of the first. Two quartets, four distinct patches each.
- **same_word**: four patch centers inside one original Rosetta word box. For
  each eligible box, take the smallest patch index, then greedily maximise minimum
  squared grid distance until four are selected. This spreads the selection;
  it does not guarantee complete coverage of a large word. Shuffle eligible boxes
  with seed `2026111603:word:question_id`, select two distinct quartets, without
  matching OCR text to the question or answer. Multiple boxes can overlap.

Candidates are fixed before any intervention is scored. No policy uses the
target answer, ground-truth answer region, measured singleton utility or joint
effects. Attention is a relevance proxy, not a causal contribution measure.
All selected patch IDs remain fixed across depths. Selection at block 2 uses
more model computation than is available before block 0, so the boundary-0
comparison is diagnostic and not a deployable pre-decoder pruning algorithm.

Question queries exclude reference OCR, output instructions, system/role text
and answer tokens. The full input still includes official reference OCR. Exact
token boundaries are checked against the rendered prompt and decoded question.
Because the decoder is causal and OCR occurs after the question, question states
cannot attend to that later OCR text. Attention includes original RoPE and causal
mask, with FP32 scores/softmax from FP16 projections. Explicit weighted values
are compared with independent PyTorch SDPA (maximum error <5e-5); future-key
weights must be exactly zero. Selection uses a side computation from captured
states; the scoring backend remains FlashAttention.

## Word geometry, eligibility and assets

Source: official [Rosetta OCR v0.2 validation JSON](https://dl.fbaipublicfiles.com/textvqa/data/TextVQA_Rosetta_OCR_v0.2_val.json),
9,830,753 bytes. TextVQA CC BY 4.0; Singh et al., *Towards VQA Models That Can
Read* (2019), Rosetta OCR attribution retained. Raw JSON stays Git-ignored under
`artifacts/`; its SHA256 and exact selected boxes/text are saved in the manifest.
Personal quota checked before download: ~33.5 GB used, 240 GB soft / 250 GB hard.

Map normalized original image boxes through the actual `image_aspect_ratio=pad`
preprocessing: square padding with integer floor offsets, resize to 336, grid
24x24 with 14-pixel patches. Verify original image dimensions and image hashes.
Eligibility requires nonempty OCR text, rotation 0, at least four patch centers
inside the supplied axis-aligned box, and two distinct candidate quartets.
Boxes are detector regions, not pixel masks or proof that patch representations
contain only that word. A patch's receptive field can include surrounding context.

**89 of 200 questions (89 images)** are eligible. Keep all 200 questions for
question-policy comparisons; same-word comparisons must restrict **all criteria**
to those same 89 questions/images. Do not compare its subset mean to the 200-
question baseline mean. Ineligible questions are not silently given local/random
fallback groups. The first five eligible examples are placed first solely for
the technical probe; no main example is dropped. Coverage is outcome-blind and
conditional on box size and image preprocessing.

## Execution and provenance

```bash
module load Python/3.11.3-GCCcore-12.3.0
artifacts/analysis-env/bin/python experiments/semantic_groups/test_policies.py
.venv/bin/python experiments/semantic_groups/prepare.py
qsub experiments/semantic_groups/probe.pbs
qsub -W depend=afterok:PROBE_JOB_ID experiments/semantic_groups/explore.pbs
```

Preparation is CPU-only. GPU selection/inference require the PBS allocation and
the existing exclusive-node H100 guard. No new Python packages, model weights or
upstream code changes. Checkpoint revisions and licenses remain those recorded
by the [baseline](../textvqa20/DATA_DOWNLOAD.md).

Probe: five eligible questions, one quartet of each of seven criteria, boundaries
0/24, plus cached/uncached/full-retention checks. Main: all 200, two quartets per
available criterion, **12,890 group/depth records**, at most **195,350 unique
conditions** (overlap reduces count). Estimated main runtime 45–60 minutes from
the previous ~30-minute 114,830-condition run; request two hours. Exclusive
placement reserves the node even when only one physical GPU is used.

Job output `artifacts/semantic-groups-{probe,explore}-JOBID/` records source copies,
environment/GPU, selection timing and load separately from scorer timing/load,
question attention vectors/positions/checks, word eligibility/boxes, frozen
manifest, raw conditions, full checks, exact decompositions and independent audit.
Previous candidate-selection times remain inherited provenance, not a new cost.
Warm-up is excluded from per-condition latency. The main job is released only
if selection, inference, audit and summary of the probe all exit successfully.

## Analysis specified before results

Compare all six non-word criteria on all 200 questions and all seven criteria on
the same 89 eligible questions. Average within images and use paired image-cluster
resampling; report joint gain, signed additive excess, |H4|, original event flags,
log-scale diagnostics and geometry. Report the two rank bands separately as a
sensitivity check, not the best band. Do not adjust thresholds after seeing data.
No formal independence of quartets/conditions; bootstrap intervals exploratory,
pointwise and conditional on candidates. No held-out confirmation is claimed.

Selecting relevant tokens can increase singleton utility without uncovering
complementarity. Selecting a word box can still miss needed partners outside
the box. High-order functional terms are response-scale dependent, not Shannon
synergy; small late effects retain the previously documented numerical limits.
