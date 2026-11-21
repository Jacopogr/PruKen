# Representation-based quartet candidates

The run completed and passed its independent audit; see [RESULTS.md](RESULTS.md)
for the matched criterion comparison, timing and limitations.

Compare uniform, local 2x2, similar and diverse groups on the same 200 no-OCR
TextVQA questions and layers 0, 8, 16, 24, 28 as the previous quartet experiment.
This is exploratory candidate selection; it does not yet resolve numerical or
intervention-context sensitivity. No new dataset or model is required.

## Fixed selection protocol

Use FP16 projected visual embeddings **before decoder layer 0**, with FP32 L2
normalization/cosine products and TF32 disabled. The selector never uses question
text, target answers or intervention outcomes. Keep selected patch IDs fixed at
all depths. Selection is completed for every image before scoring begins, and
the resulting manifest is hashed by the scoring harness.

Two four-token groups per criterion per question (eight total):

- Uniform: sample four distinct patches uniformly from all 576.
- Local: a 2x2 window containing the sampled anchor. Its top-left row/column is
  the anchor coordinate clamped to 22 at the bottom/right edge. This is an
  anchor-based control, not uniform sampling over windows.
- Similar: the anchor and its three cosine-nearest other patches.
- Diverse: the same anchor, then greedy max-min cosine-distance selection.

Draw two distinct anchors with Python Random seeded by `2026111601:question_id`.
Break cosine ties by lowest patch index. Members are distinct within each group;
overlap **between groups/criteria is allowed** and recorded. Consequently group
records are dependent, and shared conditions are evaluated once. Selection must
not enforce disjointness across criteria, which would change their candidate pools.
All criteria have the same group count; uniform sampling does not require an anchor.
Save repeat/anchor, mean pairwise cosine and mean Manhattan distance per group.

Similarity/diversity are heuristic descriptors, not demonstrated redundancy or
complementarity. Geometry may mediate their effects; report its distribution
before interpreting a difference. Two repeats provide limited candidate coverage.
These projected embeddings are image-dependent, not question-conditioned.

## Evaluation and controls

Reuse the validated [quartet harness](../group_interactions/README.md): all 16
subsets, first target-token probability and log probability, original positions,
fixed text states, FP16 with FlashAttention, no quantization, no reference OCR.
Original thresholds are unchanged. Probe: five questions, one group per criterion,
boundaries 0/24, full-retention and cached/uncached checks. Main: 200 questions,
two groups per criterion, five boundaries, 8,000 group/depth records and **at most
122,000 conditions** (overlap can reduce this). Audit counts unique coalitions.

Timing excludes suffix warm-up; load and candidate-selection times are saved
separately. Candidate timing includes image preprocessing and feature extraction;
it is not decoder inference. Retain model/environment revisions and source copies
under the run directory. Existing assets/licenses remain as documented in the
[download guide](../textvqa20/DATA_DOWNLOAD.md); no upstream source is modified.

Expected main runtime is roughly 30–40 minutes on one H100, extrapolated from
the earlier 122,000-condition run (31m28s). This is an estimate, not a measurement
of the new protocol. Exclusive placement reserves the node, including any second
physical GPU. Request two hours to cover selection, checks and variation.

```bash
module load Python/3.11.3-GCCcore-12.3.0
artifacts/analysis-env/bin/python experiments/representation_groups/test_selection.py
qsub experiments/representation_groups/probe.pbs
# After successful probe, use its returned numeric job ID:
qsub -W depend=afterok:PROBE_JOB_ID experiments/representation_groups/explore.pbs
```

The dependency releases the main job only if selection, scoring and CPU audit
all pass. Run paths: `artifacts/representation-groups-{probe,explore}-JOBID/`.
Use `qstat -f JOB_ID`, `qstat -fx JOB_ID` after completion, and `tail -f` on
`job.log`. Completed runs require PBS exit 0, passed `results/audit.json` and
`results/complete.json`.

## Analysis plan

Compare equal-image-weighted joint gain, signed additive excess, |H4| and the
unchanged threshold event frequencies across all four criteria. Pair resampling
by image across criteria/depths; report distributions, tails and spatial distances.
Do not choose the best group per criterion, change thresholds after seeing results,
or treat 8,000 records as independent observations. Local controls here differ
from the earlier manifest; compare criteria within this matched run.

Positive effects motivate context/precision controls before a new pruning method.
Null results limit these particular candidate policies and intervention, not all
possible joint coding. Any confirmatory hypothesis needs new image-disjoint data.
