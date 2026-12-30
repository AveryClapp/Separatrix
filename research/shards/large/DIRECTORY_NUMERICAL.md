# D143 · numerical directory restore

Seven scouts matched 1,319 source verdicts and 49 target jobs matched 1,531 verdicts.

Median source job including telemetry and catalog 3233.43 ms. Catalog 36.64 ms. Hybrid calibration and vector write 8975.96 ms.

Median ordinary inventory 905 files, 20.41 MiB. Directory and compact matched full and bound admission respectively.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_directory | 505 | 11.08 | 268.36 | 0.25 | 3166.35 | 6339.20 | 15315.16 |
| single_full | 505 | 11.08 | 333.56 | 0.04 | 2694.73 | 5839.17 | 5839.17 |
| single_directory | 505 | 11.08 | 272.93 | 0.05 | 2645.03 | 5941.96 | 5941.96 |
| single_bound | 212 | 9.68 | 126.18 | 0.04 | 2576.36 | 5704.04 | 5704.04 |
| single_compact | 212 | 9.68 | 113.37 | 0.05 | 2585.52 | 5840.91 | 5840.91 |
| single_large | 60 | 5.36 | 38.00 | 0.04 | 2740.58 | 5946.32 | 5946.32 |
| single_none | 0 | 0.00 | 0.00 | 0.07 | 2843.04 | 6198.83 | 6198.83 |

Paired median savings and wins in seven blocks. A zero baseline has no ratio.

| Candidate | Control | Restore | Target | Pair |
|:--|:--|--:|--:|--:|
| single_directory | single_full | 9.54% (6) | -1.16% (3) | -0.52% (3) |
| single_compact | single_bound | 6.06% (6) | -2.06% (3) | -0.93% (3) |
| single_compact | single_directory | 57.04% (7) | 3.93% (6) | 1.71% (6) |
| single_directory | median_directory | 1.79% (4) | 13.28% (7) | 6.75% (7) |
| single_compact | single_large | -211.16% (0) | 5.51% (6) | 2.61% (6) |
| single_compact | single_none | — | 9.68% (7) | 4.58% (7) |

single_directory criterion missed. single_compact criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_directory | 0.36 | 45.00 | 1560.84 | 1290.46 | 8263.87 |
| single_full | 0.24 | 0.33 | 1248.55 | 1038.26 | 7007.53 |
| single_directory | 0.25 | 0.32 | 1320.57 | 1099.67 | 7111.11 |
| single_bound | 0.24 | 0.33 | 1309.32 | 1153.42 | 7317.71 |
| single_compact | 0.24 | 0.33 | 1365.78 | 1132.93 | 7371.19 |
| single_large | 0.24 | 0.33 | 1368.68 | 1348.75 | 8043.92 |
| single_none | 0.26 | 0.35 | 1279.67 | 1568.42 | 8473.18 |
