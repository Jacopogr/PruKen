# Removing four patches from a DivPrune context

PBS job `550693` completed on 18 November 2026 in 3 h 29 min 38 s on a V100 using FP16 eager attention. All 8,320 conditions passed the main audit. The pilot reused 20 previously explored images, with six candidate quartets per image. Both selectors use reference answers and remove the quartet with the smallest sum of isolated patch contributions. Uniform removal averages the scores of all six choices within each image. [Protocol](PROTOCOL.md) · [Configuration](results/config.json) · [Audit](results/audit.json)

| Decoder boundary | Initial tokens | Context score (%) | After first-token choice (%) | After weighted-variant choice (%) | After uniform removal (%) | Images with joint harm and four neutral single deletions |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 72 | 62.50 | 65.50 | 59.00 | 60.75 | 3/20 |
| 0 | 144 | 64.00 | 64.00 | 62.50 | 60.17 | 2/20 |
| 20 | 72 | 55.50 | 55.50 | 55.50 | 55.50 | 0/20 |
| **20** | **144** | **60.50** | **60.50** | **60.50** | **59.33** | **0/20** |

At the prespecified boundary 20 and budget 144, the paired difference in generated TextVQA score was **0.00 percentage points**. The selectors chose different quartets on 14/20 images and tied on score on every image. Only one image had any score variation across the six possible removals. These observations limit the ability of this pilot to distinguish the selectors at depth. [Summary and paired intervals](results/analysis.json) · [Per-image choices](results/decisions.json) · [All candidate outcomes](results/groups.json)

At boundary 0, joint deletion harmed the generated score despite all four single deletions preserving it in three quartets on three images at budget 72 and two quartets on two images at budget 144. Both budgets use the same cohort. The published JSON exports come from the completed run and can be checked with `sha256sum -c SHA256SUMS` inside the results directory.
