# Technical probe 538444

Completed on H100 NVL (`hpc3-g05-n01`), 2026-11-16 23:37:06–23:41:11 CET,
PBS exit 0, recorded walltime 4m04s. Five previously explored images were used,
so no new confirmation outcomes entered implementation or budget decisions.

FP16 eager and FP32 eager controls each have 68 original conditions at boundaries
0/24. The five-image FP16 FlashAttention probe has 458 original conditions. All
three completeness/scoring/variant arithmetic audits passed; no generation hit
the cap. Every relevant new EOS-terminated variant pass was compared against an
independent ordinary-model pruning-hook forward for the first frozen variant.
This complements the existing cache, position and pruning checks.

The existing FP16 cache-versus-parallel probability sensitivity warnings remain:
5 in eager and 3 in FlashAttention; FP32 has no such warning. They are retained
in the evidence and do not constitute zero numerical error.

On matched conditions:

| Comparison | Max first-token probability difference | Max finite-set log-mass difference |
|---|---:|---:|
| FP16 eager vs FP16 FlashAttention | 0.21239 pp | 0.01516 nats |
| FP32 eager vs FP16 eager | 1.14967 pp | 0.03286 nats |

There are 68 matched first-token conditions and 12 matched finite-set conditions,
on only two images. Weighted and unweighted finite-set differences coincide in
these particular controls; nontrivial weights are also covered by CPU unit tests.
These observations are not universal bounds and do not prove rank stability
on the fresh sample. FP32 uses cast loaded weights; greedy generation is not
repeated in FP32. Small contrasts require caution and possible follow-up.

Measured base cost is 0.16567s per original condition. A variant pass costs
0.04818s on average **including extra probe-only independent validation work**.
Budgeting conservatively uses those times and upper bounds before group overlap:

| Sample | Original conditions (upper bound) | Variant passes (upper bound) | Projected work | With 40% headroom + 10min |
|---|---:|---:|---:|---:|
| 200 | 92,000 | 46,760 | 4.860h | 6.970h |
| 500 | 230,000 | 114,960 | 12.123h | 17.139h |

The selected main request must fit the measured budget. Earlier 9.76h for 500
images concerned the old protocol without variant passes. New references have
longer tails than this small probe, and actual generation lengths remain unknown.
Raw probe outputs are retained under the ignored artifact directory; compact
audits/configuration/checks are versionable in `probe_results/`. Full comparisons
and timing arithmetic are in `readiness200.json` and `readiness500.json`.
