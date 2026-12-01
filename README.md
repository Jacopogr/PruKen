# PruKen

Advanced Computer Vision course project at the University of Trento, by Jacopo Grassi and Davide Sarti. We study how the choice of visual patches and the choice of answer tokens affect pruning in LLaVA-1.5-7B. Our starting point is Wang et al., *When Token Pruning Is Worse than Random* (CVPR 2026). [Paper](https://arxiv.org/abs/2512.07580)

## Experiments and results

| Experiment | Finding | Evidence |
| --- | --- | --- |
| Window cooperation on TextVQA | At layer 0, 14 of 200 images had a sampled group of eight windows that improved the generated answer even though no individual window did. In the baseball example, keeping both highlighted windows recovered the jersey number 14. | [Depth curves](experiments/window_interactions/results/curves.csv) · [Baseball case and minimal subsets](experiments/window_interactions/minimal_subsets/results/minima.json) |
| Answer scoring at a fixed budget | On 336 TextVQA images, keeping 72 of 576 visual tokens at layer 3 gave a 6.2 percentage-point gain for our full-answer ranking over canonical first-token ranking (paired 95% CI 3.0 to 9.5). The comparison also changes the allowed spellings. | [Per-image scores](experiments/criterion_budget/results/per_image.csv) · [Spelling control](experiments/first_token_case/results/summary.json) |
| Reproduction of the paper’s Fig. 6b | Across six depths and two budgets on 1,000 TextVQA questions, our score gained 3.59 points on average over first-token ranking. Our reconstruction of the appendix’s free-running score gained 0.48 points. | [Figure](experiments/fig6b_reproduction/results/fig6b_reproduction.png) · [Paired estimates](experiments/fig6b_reproduction/results/summary.json) · [Protocol](experiments/fig6b_reproduction/PROTOCOL.txt) |
| Transfer to VQAv2 | With spelling variants matched, full-answer scoring gained 1.83 points on 400 images. In an exploratory subgroup of 36 single-digit references, scoring the digit raised the score from 57.8% to 71.9%. Adding the end token preserved the answer credit on every image. | [Overall comparison](experiments/vqav2/results/main/summary.json) · [Digit and end-token ablation](experiments/vqav2/digit_prefix/results/summary.json) |

Both reference-based rankings use annotated answers to select patches. The model then generates its answer freely, and the benchmark grades that output. The [learned-selector experiment](experiments/learned_selector/results/summary.json) tests transfer to a selector that can run without answer annotations. Further controls cover [decoder depth](experiments/criterion_depth/results/summary.json), [late removal on 3,000 complementary image pairs](experiments/vqav2/complementary_pairs/confirmation/results/summary.json), and [restoration on a separate TextVQA cohort](experiments/window_interactions/restoration_replica/results/summary.json).

## Recalculate a headline result

Run this from the repository root with Python 3. It reads the stored per-question scores and averages the full-answer minus first-token difference over the same 12 settings as the slide. The expected output is `+3.59 percentage points`.

```python
import csv
from statistics import mean

with open("experiments/fig6b_reproduction/results/per_question.csv", newline="") as file:
    rows = list(csv.DictReader(file))

gain = mean(
    float(row[f"{layer}/C/{budget}"]) - float(row[f"{layer}/A/{budget}"])
    for row in rows
    for layer in (0, 1, 3, 10, 16, 20)
    for budget in (72, 144)
)
print(f"{100 * gain:+.2f} percentage points")
```

## Run the experiments

Saved figures, CSVs and JSON summaries can be inspected on CPU. For new inference runs, use the [environment setup](experiments/textvqa20/setup.sh) and [checkpoint downloader](experiments/textvqa20/download_models.py). Place the data under `artifacts/` as described in the [versioned data preparation guide](https://github.com/Jacopogr/PruKen/blob/97dd6d1eb084902f6d65209e7dc6214bf15d7722/experiments/textvqa20/DATA_DOWNLOAD.md). The Fig. 6b study uses TextVQA validation images, the official annotations and OCR prompts. Its [freeze job](experiments/fig6b_reproduction/freeze.pbs), [inference job](experiments/fig6b_reproduction/run.pbs) and [analysis job](experiments/fig6b_reproduction/analyze.pbs) contain the UniTN PBS settings.

Frozen protocols read by jobs or included in their checksums are stored as `PROTOCOL.txt` or `ROBUSTNESS_PROTOCOL.txt`. For a byte-for-byte check against a historical run’s source manifest, use the Git revision recorded by that run. Earlier reports and protocols are available in the [documentation snapshot](https://github.com/Jacopogr/PruKen/tree/97dd6d1eb084902f6d65209e7dc6214bf15d7722).

## Upstream code and attribution

The [vendored implementation](third_party/information-horizon) comes from Wang et al.’s [Information-Horizon commit 75909b2](https://github.com/YahongWang1/Information-Horizon/tree/75909b2936a13d7214e83514f0bc0cb9cc91139e) and carries the [upstream Apache 2.0 license](third_party/information-horizon/LICENSE). Its authors credit LLaVA, DivPrune and DART. PruKen initializes the optional pruning layer for full-model inference and supplies inline package metadata for the vendored package. TextVQA and VQAv2 are credited to Singh et al. and Goyal et al., respectively. Model weights and benchmark images are distributed separately.
