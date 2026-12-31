# D163 · mixed stripe width

Seven scouts matched 51,741 source verdicts and 28 target jobs matched 51,911 verdicts.

Median source job including telemetry and catalog 13125.03 ms. Catalog 32.93 ms. Hybrid calibration and vector write 44630.10 ms.

Median ordinary inventory 778 files, 17.39 MiB. Every arm uses the directory cutoff and upstream reporting.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_stock | 290 | 13.04 | 159.49 | 6.90 | 15727.10 | 28920.79 | 73550.89 |
| single_stock | 290 | 13.04 | 163.24 | 0.09 | 12341.91 | 25466.94 | 25466.94 |
| release_stock | 290 | 13.04 | 163.82 | 0.09 | 12466.27 | 25638.93 | 25638.93 |
| elastic_stock | 290 | 13.04 | 160.35 | 0.08 | 12218.45 | 25369.44 | 25369.44 |

Leader widths in block order. Single and release use the same
width. Release and elastic immediately claim after the first file.

| Policy | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|:--|--:|--:|--:|--:|--:|--:|--:|
| Release | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| Elastic | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| Fixed setup (offline) | 2 | 2 | 2 | 2 | 2 | 2 | 2 |

Elastic changed width against release in 7/7 blocks. An exploratory replay with setup fixed at 50 µs per case changed the elastic decision in 0/7. No separate timing for that replay.

Live arms only. Medians in ms. Collection sums elapsed collection
time over workers. Copies counts collections beyond one per file.
Gap is the longest worker process minus the worker mean. These
quantities overlap with process time.

| Arm | Copies | Collection | Gap |
|:--|--:|--:|--:|
| single | 2 | 4773.46 | 42.06 |
| release | 2 | 4855.90 | 40.28 |
| elastic | 1 | 4626.49 | 96.62 |

Paired median savings and wins out of seven. Range gives the
smallest and largest individual target savings.

| Candidate | Control | Target | Range | Pair |
|:--|:--|--:|--:|--:|
| elastic_stock | median_stock | 22.73% (7) | 21.39% to 23.97% | 12.34% (7) |
| elastic_stock | single_stock | 1.33% (7) | 0.24% to 2.48% | 0.65% (7) |
| elastic_stock | release_stock | 1.96% (7) | 0.17% to 5.09% | 0.96% (7) |
| release_stock | single_stock | -1.36% (2) | -2.74% to 1.17% | -0.66% (2) |
| single_stock | median_stock | 21.92% (7) | 20.22% to 22.55% | 12.01% (7) |

Elastic criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_stock | 9.30 | 319.96 | 8093.23 | 7278.79 | 42593.96 |
| single_stock | 1.17 | 6.51 | 6386.34 | 5663.36 | 36029.94 |
| release_stock | 1.18 | 6.71 | 6254.31 | 5952.75 | 36341.56 |
| elastic_stock | 1.40 | 6.46 | 5518.24 | 6385.83 | 35546.72 |
