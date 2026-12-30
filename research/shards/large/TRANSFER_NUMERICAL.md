# D131 · numerical cache transfer

Seven scouts matched 1,319 source verdicts and 35 target jobs matched 1,531 verdicts.

Median source job including telemetry and catalog 2977.15 ms. Catalog 36.14 ms. Hybrid calibration and vector write 8975.92 ms.

Median ordinary inventory 905 files, 20.41 MiB. Half-budget selections differed in 7/7 blocks.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_full | 505 | 11.08 | 323.71 | 0.22 | 3060.71 | 5995.92 | 14971.85 |
| live_none | 0 | 0.00 | 0.00 | 0.06 | 2750.62 | 5727.77 | 5727.77 |
| live_full | 505 | 11.08 | 315.18 | 0.04 | 2581.01 | 5571.70 | 5571.70 |
| live_large | 60 | 5.36 | 36.66 | 0.03 | 2490.17 | 5442.63 | 5442.63 |
| live_shared | 236 | 9.96 | 129.62 | 0.04 | 2461.69 | 5422.17 | 5422.17 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| live_shared | median_full | 18.50% (7) | 9.57% (7) |
| live_shared | live_none | 9.83% (7) | 4.82% (7) |
| live_shared | live_full | 6.10% (6) | 2.68% (6) |
| live_shared | live_large | 0.62% (6) | 0.29% (6) |
| live_full | live_none | 4.31% (7) | 2.07% (7) |
| live_full | median_full | 15.67% (7) | 8.11% (7) |

Target criterion met.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_full | 0.36 | 42.64 | 1500.43 | 1228.52 | 7906.11 |
| live_none | 0.29 | 0.32 | 1264.37 | 1480.80 | 8196.86 |
| live_full | 0.23 | 0.32 | 1278.92 | 1002.82 | 6790.60 |
| live_large | 0.24 | 0.30 | 1180.90 | 1250.60 | 7295.98 |
| live_shared | 0.26 | 0.31 | 1230.69 | 1056.76 | 6887.27 |
