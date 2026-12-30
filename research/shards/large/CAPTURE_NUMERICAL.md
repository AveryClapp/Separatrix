# D152 · numerical empty capture

Seven scouts matched 1,319 source verdicts and 28 target jobs matched 1,531 verdicts.

Median source job including telemetry and catalog 2992.36 ms. Catalog 36.13 ms. Hybrid calibration and vector write 8975.93 ms.

Median ordinary inventory 905 files, 20.41 MiB. All arms admitted identical files per block. Median denotes individual hybrid.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_stock | 212 | 9.68 | 127.42 | 0.23 | 2970.90 | 5893.20 | 14869.13 |
| median_guard | 212 | 9.68 | 112.55 | 0.23 | 2892.22 | 5858.58 | 14834.51 |
| single_stock | 212 | 9.68 | 109.60 | 0.04 | 2384.37 | 5376.73 | 5376.73 |
| single_guard | 212 | 9.68 | 112.41 | 0.04 | 2394.83 | 5409.20 | 5409.20 |

Median totals across all workers per job. Empty fraction is
computed within each guarded job before taking the median.
Sections count nonempty stdout and stderr sections for the
current phase of each report.

| Arm | Empty | Fallback | Empty fraction | Sections |
|:--|--:|--:|--:|--:|
| median_stock | — | — | — | 0 |
| median_guard | 9258 | 0 | 100.0000% | 0 |
| single_stock | — | — | — | 0 |
| single_guard | 9210 | 0 | 100.0000% | 0 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| single_guard | single_stock | -0.86% (3) | -0.38% (3) |
| median_guard | median_stock | 3.24% (6) | 1.58% (6) |
| single_stock | median_stock | 19.87% (7) | 9.91% (7) |
| single_guard | median_guard | 17.25% (7) | 8.25% (7) |

Live panel criterion met.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_stock | 0.35 | 40.79 | 1529.00 | 1291.50 | 8218.08 |
| median_guard | 0.35 | 41.03 | 1488.36 | 1293.94 | 8018.60 |
| single_stock | 0.22 | 0.30 | 1195.10 | 1082.50 | 6797.79 |
| single_guard | 0.23 | 0.35 | 1199.07 | 1071.26 | 6738.02 |
