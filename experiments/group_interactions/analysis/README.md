# Matched comparison of subset sizes 1–4

Post-hoc CPU analysis of the completed no-OCR run `530826`; no new model inference.
The same quartet members, target, image, prompt and original positions are used
for all sizes. Every subset is included: 4 singletons, 6 pairs, 4 triples and
1 quartet per parent group. No best-subset selection is performed.

## Main conclusion

**Increasing group size does not reveal an average superadditive gain in this
sample.** Some early groups have useful nonadditivity, but the original pattern
of all-negligible singleton contributions and a large joint contribution is not
observed at the fixed thresholds. Late effects are small and do not provide
convincing evidence of a hidden group-level benefit under this intervention.
This is an exploratory, protocol-specific conclusion, not a universal absence
of joint coding or a measurement of zero correlation.

The table shows equal-image-weighted mean gains in **probability points** relative
to retaining no visual tokens at that boundary. These are not answer accuracies.

| Boundary | 1 token | 2 tokens | 3 tokens | 4 tokens |
|---|---:|---:|---:|---:|
| 0 | +0.4390 | +0.8305 | +1.2156 | +1.5740 |
| 8 | +0.0224 | +0.0264 | +0.0244 | +0.0222 |
| 16 | -0.0027 | -0.0067 | -0.0114 | -0.0157 |
| 24 | -0.0055 | -0.0101 | -0.0144 | -0.0181 |
| 28 | -0.0023 | -0.0043 | -0.0061 | -0.0084 |

At boundary 0, four times the average singleton gain predicts **+1.7560 pp**,
compared with the observed +1.5740 pp. The average additive excess is **-0.1819 pp**
with a pointwise exploratory 95% image-cluster bootstrap interval of
**[-0.4291, +0.0342] pp**. This does not establish an average positive excess.
For pairs, the average excess is -0.0475 pp; for triples -0.1013 pp. Growth of
joint gain with group size alone is therefore not evidence of complementarity.

![Matched subset-size depth profiles](size_depth.png)

The right panel is the mean magnitude of the inclusion-exclusion coefficient
of order n. For n=1 it is the singleton effect. It is not total group utility;
a large fourth-order coefficient can coexist with negative additive excess.
Higher-order coefficients at late layers can also amplify numerical errors.

## How frequent are appreciable effects?

The following additional filters are **post-hoc descriptive diagnostics**, not
new preregistered discovery criteria. The original event remains unchanged.

| Boundary | Groups with joint gain >5 pp and additive excess >2 pp | Images represented | Groups with absolute H4 >1 pp | Images represented |
|---|---:|---:|---:|---:|
| 0 | 21 / 1,600 | 11 / 199 | 51 / 1,600 | 22 / 199 |
| 8 | 1 / 1,600 | 1 / 199 | 3 / 1,600 | 2 / 199 |
| 16 | 0 / 1,600 | 0 / 199 | 0 / 1,600 | 0 / 199 |
| 24 | 0 / 1,600 | 0 / 199 | 1 / 1,600 | 1 / 199 |
| 28 | 0 / 1,600 | 0 / 199 | 0 / 1,600 | 0 / 199 |

Thus nonadditivity is not just one isolated example, but large useful effects
are uncommon and concentrated early. Absolute H4 includes **negative** terms;
it is not a count of beneficial group effects. The two columns answer different
questions and must not be conflated.

For the first event at layer 0, the image-weighted group frequency is about
1.32%, with exploratory interval [0.57%, 2.20%]. This is a group frequency,
not the fraction of images with any event. The latter observed count is 11/199.
The bootstrap is not used to report a misleading [0,0] population interval for
all-zero observed events.

The early H4 magnitude distribution has a long tail: the largest absolute term
accounts for about **23.5%** of the sum of absolute H4, and the largest 16 terms
(1% of groups) account for **56.4%**. The median |H4| at layer 0 is only about
0.0000083 pp, while the 99th percentile is 2.01 pp. An extreme case is useful for
implementation/interpretation checks but is not representative of this distribution.

## Threshold sensitivity

Holding joint gain >5 pp and additive excess >2 pp fixed, vary the maximum
allowed absolute singleton gain. This grid was chosen during post-hoc analysis;
it does not redefine or overturn the original criterion.

| Boundary | Singleton limit 0.5 pp | Original limit 1 pp | Limit 2 pp | Limit 5 pp |
|---|---:|---:|---:|---:|
| 0 | 0 | 0 | 1 | 8 |
| 8 | 0 | 0 | 1 | 1 |
| 16 | 0 | 0 | 0 | 0 |
| 24 | 0 | 0 | 0 | 0 |
| 28 | 0 | 0 | 0 | 0 |

The negative result is therefore about a particular definition of negligible
individual contribution, not a threshold-independent absence of interaction.
Relaxing 'negligible' admits a few early cases; it does not produce a widespread
late-layer effect on this sample. The one early 2-pp case corresponds to the
previously selected example, so this is not independent validation of it.

![Magnitude distribution and post-hoc threshold sensitivity](distribution_sensitivity.png)

The survival curves treat group/depth records descriptively; they are not
independent-sample statistical estimates. Values below the display floor are
clipped for log-axis plotting only; statistics use the original numbers.

## Depth, geometry and response scale

With matched groups and paired image resampling, mean |H4| decreases from
0.1859 pp at layer 0 to 0.0098 pp at layer 28. The paired difference is
-0.1761 pp, interval [-0.3115, -0.0774] pp. These pointwise exploratory intervals
support the descriptive depth decline within this protocol; they are not a
multiple-comparison-corrected confirmation or proof of an exact horizon.

At boundary 0 local groups have a greater mean |H4| than dispersed groups:
paired difference +0.2012 pp, interval [+0.0336, +0.4487] pp. The corresponding
intervals at other boundaries cross zero. Tail concentration, group sampling
and response scale limit generalization of this early geometry difference.

The probability and log-probability H4 signs agree for 238/242 boundary-0 groups
with |H4| >0.1 pp; at later boundaries they agree for 158/158, 59/59, 58/58 and
48/48 groups passing that probability-scale filter. This shows that those signs
usually survive this transformation, **not** that magnitude, group ranking or
mechanism is scale invariant. The filter is post hoc and selects by probability
magnitude; it is not an unbiased scale-agreement test on all groups.

Aggregation can depend substantially on scale: at boundary 0 the quartet mean
probability gain is +1.5740 pp, while mean log gain is +0.0203 natural-log units
with interval [-0.0519, +0.0960]. At boundaries 8/16 mean log gain remains positive
even when mean probability gain is close to zero. Different examples have different
baseline probabilities. A probability-scale null is not universal lack of utility.
All signed, absolute and log-scale metrics are included in the numeric export.

## Statistical method and limitations

1. Compute each statistic for **all** subsets of a given size within a quartet.
2. Average parent quartets/questions within each image and geometry stratum.
3. Give each of the **199 images equal weight** (one image has two questions).
4. Use 5,000 image-cluster bootstrap replicates, seed 20261116. The same image
   resamples are reused across sizes, depths and geometry for paired contrasts.

Intervals are 95% percentile, **pointwise and exploratory**, without multiplicity
correction. They condition on the sampled candidate groups. They do not estimate
uncertainty from different groups on each image, numerical precision or the
validity of the intervention. This is not held-out confirmation; the images come
from an existing exploratory sample. No formal rejection of a global null is claimed.

Original reference OCR is absent, but later text states already carry visual
information. Retaining only a tiny group is a severe intervention. First-token
scoring omits later answer dependence. The zero no-op check does not bound numerical
error for changed subset shapes; high-order cancellation especially needs controls.
The causal effect of removing OCR cannot be isolated by comparison with the earlier
pair study, whose groups also differ. No Shannon/PID interpretation is warranted.

## Evidence and reproduction

- [analysis.json](analysis.json): all metrics, intervals, contrasts, event counts,
  sensitivity, scale checks, concentration and raw-file hashes.
- [size_metrics.csv](size_metrics.csv): means/intervals in **probability fractions**
  and natural-log units; multiply probability effects by 100 for pp.
- Charts are also supplied as SVG and PDF for editing/export.
- [environment.txt](environment.txt): separate CPU plotting environment; inference
  environment unchanged. Full per-parent-group/size records remain Git-ignored
  at `artifacts/groups-noocr-explore-530826.hpc3-head1.unitn.it/size_analysis/`.

From the repository root, with Python 3.11 and the recorded analysis dependencies:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MPLCONFIGDIR="$PWD/artifacts/matplotlib-cache"
artifacts/analysis-env/bin/python experiments/group_interactions/test_sizes.py
artifacts/analysis-env/bin/python experiments/group_interactions/analyze_sizes.py \
  artifacts/groups-noocr-explore-530826.hpc3-head1.unitn.it/results \
  --output artifacts/groups-noocr-explore-530826.hpc3-head1.unitn.it/size_analysis \
  --bootstrap 5000 --seed 20261116
```

To create an isolated environment on a fresh machine:

```bash
python3 -m venv artifacts/analysis-env
artifacts/analysis-env/bin/python -m pip install -r experiments/group_interactions/analysis/environment.txt
```

No new GPU computation, commit or push was performed. The CPU tests check exact
subset averaging and additive, pair-driven and pure-four-way response functions.

## Decision

The data justify reporting a **distributional result**: sampled early groups
sometimes exhibit substantial nonadditivity, but an average superadditive rescue
from size 1 to 4 is not established, and late probability-scale effects are small.
They do not presently justify a new group-preserving pruning method.

The next most informative experiment would test sensitivity of the matched
intervention/response measurement (e.g. full-answer dependence or controlled
background-token contexts) on a fixed calibration sample, then confirm a specific
hypothesis on new image-disjoint data. A larger-group experiment remains possible
but should test a declared hypothesis rather than repeatedly searching for a
favorable extreme. Inspecting an extreme is useful for checking mechanisms and
artifacts; it cannot replace the population-level analysis above.
