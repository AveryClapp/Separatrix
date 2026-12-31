# D164 · graph stripe width

Seven scouts matched 2,207 source verdicts and 28 target jobs matched 2,244 verdicts.

Median source job including telemetry and catalog 3137.17 ms. Catalog 56.04 ms. Hybrid calibration and vector write 7689.61 ms.

Median ordinary inventory 1334 files, 29.62 MiB. Every arm uses the directory cutoff and upstream reporting.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_stock | 492 | 23.82 | 251.11 | 0.33 | 3367.81 | 6586.21 | 14275.82 |
| single_stock | 492 | 23.82 | 284.84 | 0.07 | 2389.22 | 5536.39 | 5536.39 |
| release_stock | 492 | 23.82 | 250.93 | 0.07 | 2353.26 | 5572.66 | 5572.66 |
| elastic_stock | 492 | 23.82 | 260.32 | 0.07 | 2421.49 | 5614.57 | 5614.57 |

Leader widths in block order. Single and release use the same
width. Release and elastic immediately claim after the first file.

| Policy | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|:--|--:|--:|--:|--:|--:|--:|--:|
| Release | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Elastic | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Fixed setup (offline) | 1 | 1 | 1 | 1 | 1 | 1 | 1 |

Elastic changed width against release in 0/7 blocks. An exploratory replay with setup fixed at 50 µs per case changed the elastic decision in 0/7. No separate timing for that replay.

Live arms only. Medians in ms. Collection sums elapsed collection
time over workers. Copies counts collections beyond one per file.
Gap is the longest worker process minus the worker mean. These
quantities overlap with process time.

| Arm | Copies | Collection | Gap |
|:--|--:|--:|--:|
| single | 0 | 1402.38 | 16.02 |
| release | 0 | 1404.28 | 18.92 |
| elastic | 0 | 1409.94 | 17.43 |

Paired median savings and wins out of seven. Range gives the
smallest and largest individual target savings.

| Candidate | Control | Target | Range | Pair |
|:--|:--|--:|--:|--:|
| elastic_stock | median_stock | 29.31% (7) | 23.22% to 35.70% | 14.95% (7) |
| elastic_stock | single_stock | -0.93% (2) | -7.01% to 2.49% | -0.40% (2) |
| elastic_stock | release_stock | 0.28% (4) | -8.28% to 3.84% | 0.12% (4) |
| release_stock | single_stock | 0.41% (4) | -11.28% to 2.74% | 0.18% (4) |
| single_stock | median_stock | 30.34% (7) | 27.10% to 36.30% | 15.83% (7) |

Elastic criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_stock | 0.47 | 51.47 | 1576.01 | 1472.94 | 8530.13 |
| single_stock | 0.60 | 1.09 | 967.53 | 1103.30 | 6235.46 |
| release_stock | 0.62 | 1.10 | 966.47 | 1161.57 | 6229.55 |
| elastic_stock | 0.68 | 1.13 | 970.11 | 1128.21 | 6343.14 |
