# D142 · graph directory restore

Seven scouts matched 2,207 source verdicts and 49 target jobs matched 2,244 verdicts.

Median source job including telemetry and catalog 3106.18 ms. Catalog 55.11 ms. Hybrid calibration and vector write 7689.59 ms.

Median ordinary inventory 1334 files, 29.62 MiB. Directory and compact matched full and bound admission respectively.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_directory | 1214 | 27.05 | 584.73 | 0.34 | 3520.98 | 6572.17 | 14261.77 |
| single_full | 1214 | 27.05 | 789.28 | 0.06 | 2787.63 | 5950.00 | 5950.00 |
| single_directory | 1214 | 27.05 | 675.99 | 0.07 | 2601.42 | 5746.67 | 5746.67 |
| single_bound | 492 | 23.82 | 281.58 | 0.06 | 2408.39 | 5506.92 | 5506.92 |
| single_compact | 492 | 23.82 | 268.22 | 0.06 | 2375.72 | 5497.77 | 5497.77 |
| single_large | 135 | 14.27 | 77.80 | 0.05 | 2486.54 | 5591.22 | 5591.22 |
| single_none | 0 | 0.00 | 0.00 | 0.09 | 2921.95 | 6028.13 | 6028.13 |

Paired median savings and wins in seven blocks. A zero baseline has no ratio.

| Candidate | Control | Restore | Target | Pair |
|:--|:--|--:|--:|--:|
| single_directory | single_full | 14.85% (7) | 6.68% (7) | 3.19% (7) |
| single_compact | single_bound | 6.24% (5) | 2.88% (6) | 1.25% (6) |
| single_compact | single_directory | 55.74% (7) | 6.95% (7) | 3.19% (7) |
| single_directory | median_directory | -1.34% (2) | 27.26% (7) | 14.47% (7) |
| single_compact | single_large | -253.17% (0) | 6.17% (5) | 2.74% (5) |
| single_compact | single_none | — | 20.20% (7) | 9.86% (7) |

single_directory criterion missed. single_compact criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_directory | 0.49 | 49.07 | 1519.61 | 1343.89 | 7950.87 |
| single_full | 0.59 | 1.16 | 889.21 | 1152.08 | 6123.36 |
| single_directory | 0.65 | 1.13 | 843.76 | 1079.84 | 5927.90 |
| single_bound | 0.64 | 1.07 | 982.47 | 1160.80 | 6310.46 |
| single_compact | 0.71 | 1.07 | 993.57 | 1151.77 | 6258.09 |
| single_large | 0.59 | 1.05 | 1064.58 | 1354.24 | 7166.09 |
| single_none | 0.66 | 1.08 | 1289.95 | 1704.26 | 8696.40 |
