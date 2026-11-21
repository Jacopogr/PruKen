# Interactions between visual windows across decoder depth

One visual unit is a disjoint 2×2 window on LLaVA's 24×24 projected patch grid. At each boundary the prompt prefix sees the intact image. Text states and original positions are preserved. The model uses official TextVQA OCR prompts and greedy generation. Each image contributes equally.

## Sample and intervention

The pilot uses ten images selected by fixed seed from the completed 200-image confirmation. The first two are the matched precision controls. The main cohort uses positions 201–400 of the previously shuffled, annotation-only 500-image manifest. Only positions 1–200 received confirmation inference. The earlier baseline images are excluded. Each main image has one question and a nonempty canonical reference. Model correctness plays no role in sampling. Preparing the prior 500-image manifest from the official assets also extracts the images for this study.

For each image use two seeded uniform orderings of eight distinct windows. Keep the first 2, 4 or 8 windows, and measure each window alone. At boundaries 0, 1, 2, 4, 8, 16 and 20 use the same candidates, empty and full controls. For each ordering also compare its uniform pair with an edge-adjacent partner sampled uniformly around the same first window. A uniform partner can itself be adjacent. At 0, 4 and 8 repeat the uniform pair comparison conditioned on four other random windows. The context is sampled independently of the annotations, disjoint from both families, fixed across layers. Neither control changes the primary population.

## Outcomes and operational horizon

Primary response F is finite EOS-terminated, TextVQA-weighted answer mass, expressed as a probability. For each pair with baseline C, compute singleton gains relative to C, joint gain and J = F(C+A+B) − F(C+A) − F(C+B) + F(C). For larger groups report joint gain minus the sum of all individual window gains. This aggregates all orders of interaction. Repeat the descriptive analysis for first-token probability and generated TextVQA. A decoded event requires a score gain and no improving individual window.

The primary curve is the image-weighted mean of max(J,0) for the two uniform pairs against empty. Also report signed excess, fraction of pairs and images exceeding one percentage point and fraction of images with any decoded event. The retained-singleton comparator is the within-pair average positive singleton gain. The practical margin is fixed at 0.01 for both positive curves, meaning one point of average accepted-answer mass. Pair differences on the two numerical-control images must agree within half that margin across FP16 FlashAttention, FP16 eager and FP32 eager. This is a technical sensitivity check on those cases.

Use 10,000 paired image bootstrap resamples and a joint 95% band based on the maximum absolute centered deviation across both curves and all seven boundaries. Report the first tested boundary with an earlier excess lower bound above the margin, all subsequent excess upper bounds (including the boundary itself) below the margin, and simultaneous singleton lower bound above the margin there. Require at least one later observed boundary and variation between images for each remaining excess estimate. Otherwise report the horizon as unresolved. The result is specific to these interventions, layers and response scale. Figures and secondary paired comparisons use pointwise intervals. Similarity of deep scores alone cannot establish representational independence.

## Execution

From the repository root, prepare the frozen design once. On a clean checkout first use the baseline data/model setup and run the measurement confirmation preparation script to regenerate its input500.json from official assets. Existing matching manifests are accepted. Raw runs are stored under the ignored artifacts directory.

```bash
python3 experiments/window_interactions/prepare.py
qsub experiments/window_interactions/run.pbs
```

The ten-image pilot checks actual vendored first-prediction logits and retained positions for the empty control, corner and interior windows at boundaries 1 and 8. The runner records teacher, variant and generation timings. CUDA events split prefix and suffix timing on the upstream comparison forwards. The report also estimates runtime per main shard from measured condition and variant counts. Review the report and allocation headroom before the main study. Every shard requires the audited pilot report and matching source/design fingerprints.

```bash
pilot=artifacts/window-study/pilot-PILOT_JOB_ID
for i in {00..19}; do
    qsub -v "WINDOW_STAGE=main-$i,WINDOW_PILOT=$pilot" experiments/window_interactions/run.pbs
done
```

Each ten-image shard writes a separate job directory. Retry an incomplete shard in a fresh allocation. Pass exactly one audited directory for each distinct shard to the analysis. The example glob assumes one successful attempt per shard. Use the existing CPU analysis environment with NumPy and Matplotlib.

```bash
OPENBLAS_NUM_THREADS=1 artifacts/analysis-env/bin/python experiments/window_interactions/analyze.py \
    --output artifacts/window-study/analysis artifacts/window-study/main-??-*.hpc3-head1.unitn.it
```

Outputs include per-group effects, paired contextual and spatial comparisons, per-depth summaries, the simultaneous band, horizon decision, primary-band PDF and two-panel size/depth PDF. Inputs to the bootstrap are images. Repeated groups and layer evaluations of one image stay paired.
