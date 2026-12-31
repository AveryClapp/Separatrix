# D165 · numerical stripe width

Seven scouts matched 1,319 source verdicts and 28 target jobs matched 1,531 verdicts.

Median source job including telemetry and catalog 2949.30 ms. Catalog 36.30 ms. Hybrid calibration and vector write 8975.93 ms.

Median ordinary inventory 905 files, 20.41 MiB. Every arm uses the directory cutoff and upstream reporting.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_stock | 212 | 9.68 | 109.57 | 0.21 | 2888.41 | 5846.52 | 14822.45 |
| single_stock | 212 | 9.68 | 112.15 | 0.04 | 2456.20 | 5405.50 | 5405.50 |
| release_stock | 212 | 9.68 | 111.53 | 0.04 | 2314.46 | 5320.78 | 5320.78 |
| elastic_stock | 212 | 9.68 | 110.59 | 0.04 | 2418.99 | 5379.97 | 5379.97 |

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
| single | 0 | 1558.59 | 17.46 |
| release | 0 | 1568.12 | 18.11 |
| elastic | 0 | 1576.11 | 17.18 |

Paired median savings and wins out of seven. Range gives the
smallest and largest individual target savings.

| Candidate | Control | Target | Range | Pair |
|:--|:--|--:|--:|--:|
| elastic_stock | median_stock | 14.45% (7) | 10.11% to 23.52% | 7.28% (7) |
| elastic_stock | single_stock | 0.48% (5) | -8.56% to 7.50% | 0.21% (5) |
| elastic_stock | release_stock | -3.34% (1) | -9.66% to 5.29% | -1.47% (1) |
| release_stock | single_stock | 3.62% (6) | -7.15% to 8.30% | 1.63% (6) |
| single_stock | median_stock | 16.96% (7) | 10.11% to 21.20% | 8.37% (7) |

Elastic criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_stock | 0.33 | 42.67 | 1447.25 | 1285.90 | 7928.82 |
| single_stock | 0.23 | 0.30 | 1223.30 | 1064.10 | 6906.90 |
| release_stock | 0.24 | 0.32 | 1130.46 | 1062.93 | 6505.84 |
| elastic_stock | 0.26 | 0.31 | 1227.80 | 1072.54 | 6853.92 |
