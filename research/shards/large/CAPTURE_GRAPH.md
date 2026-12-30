# D150 · graph empty capture

Seven scouts matched 2,207 source verdicts and 28 target jobs matched 2,244 verdicts.

Median source job including telemetry and catalog 3154.69 ms. Catalog 56.54 ms. Hybrid calibration and vector write 7689.61 ms.

Median ordinary inventory 1334 files, 29.62 MiB. All arms admitted identical files per block. Median denotes individual hybrid.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_stock | 492 | 23.82 | 271.94 | 0.34 | 3458.33 | 6563.11 | 14252.72 |
| median_guard | 492 | 23.82 | 282.24 | 0.35 | 3372.56 | 6487.14 | 14176.75 |
| single_stock | 492 | 23.82 | 286.60 | 0.07 | 2406.63 | 5483.13 | 5483.13 |
| single_guard | 492 | 23.82 | 284.05 | 0.07 | 2457.03 | 5612.37 | 5612.37 |

Median totals across all workers per job. Empty fraction is
computed within each guarded job before taking the median.
Sections count nonempty stdout and stderr sections for the
current phase of each report.

| Arm | Empty | Fallback | Empty fraction | Sections |
|:--|--:|--:|--:|--:|
| median_stock | — | — | — | 0 |
| median_guard | 13850 | 0 | 100.0000% | 0 |
| single_stock | — | — | — | 0 |
| single_guard | 13590 | 0 | 100.0000% | 0 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| single_guard | single_stock | -2.25% (2) | -0.97% (2) |
| median_guard | median_stock | 2.31% (5) | 1.20% (5) |
| single_stock | median_stock | 31.23% (7) | 16.51% (7) |
| single_guard | median_guard | 26.37% (7) | 13.48% (7) |

Live panel criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_stock | 0.47 | 51.26 | 1669.03 | 1474.42 | 8724.93 |
| median_guard | 0.47 | 41.35 | 1630.61 | 1463.58 | 8659.21 |
| single_stock | 0.62 | 1.10 | 926.47 | 1200.43 | 6226.65 |
| single_guard | 0.64 | 1.29 | 990.16 | 1207.00 | 6458.24 |
