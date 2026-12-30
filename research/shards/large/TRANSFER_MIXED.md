# D132 · mixed cache transfer

Seven scouts matched 51,741 source verdicts and 35 target jobs matched 51,911 verdicts.

Median source job including telemetry and catalog 13129.23 ms. Catalog 32.86 ms. Hybrid calibration and vector write 44629.94 ms.

Median ordinary inventory 778 files, 17.39 MiB. Half-budget selections differed in 7/7 blocks.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_full | 703 | 14.97 | 436.90 | 7.59 | 15950.75 | 29076.91 | 73706.86 |
| live_none | 0 | 0.00 | 0.00 | 0.11 | 12893.44 | 26102.16 | 26102.16 |
| live_full | 703 | 14.97 | 560.06 | 0.08 | 12649.45 | 25840.13 | 25840.13 |
| live_large | 70 | 6.69 | 46.30 | 0.08 | 12586.05 | 25732.18 | 25732.18 |
| live_shared | 70 | 6.69 | 40.23 | 0.08 | 12583.31 | 25759.56 | 25759.56 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| live_shared | median_full | 21.17% (7) | 11.64% (7) |
| live_shared | live_none | 1.86% (7) | 0.93% (7) |
| live_shared | live_full | 0.42% (4) | 0.20% (4) |
| live_shared | live_large | -0.05% (3) | -0.02% (3) |
| live_full | live_none | 1.89% (6) | 0.93% (6) |
| live_full | median_full | 21.39% (7) | 11.76% (7) |

Target criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_full | 9.12 | 336.95 | 8100.32 | 7215.65 | 42555.64 |
| live_none | 1.37 | 6.80 | 6385.86 | 6371.85 | 38246.54 |
| live_full | 1.31 | 6.47 | 6319.07 | 5667.00 | 35813.92 |
| live_large | 1.27 | 6.42 | 6391.69 | 6061.54 | 37118.66 |
| live_shared | 1.26 | 6.51 | 6458.12 | 5939.39 | 37140.92 |
