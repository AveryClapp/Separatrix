# D129 · index cache transfer

Seven scouts matched 12,447 source verdicts and 35 target jobs matched 12,447 verdicts.

Median source job including telemetry and catalog 3056.53 ms. Catalog 30.20 ms. Hybrid calibration and vector write 13095.54 ms.

Median ordinary inventory 745 files, 17.22 MiB. Half-budget selections differed in 0/7 blocks.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_full | 733 | 17.02 | 459.27 | 1.59 | 3184.44 | 6226.78 | 19322.33 |
| live_none | 0 | 0.00 | 0.00 | 0.00 | 3078.08 | 6120.42 | 6120.42 |
| live_full | 733 | 17.02 | 454.04 | 0.00 | 2685.33 | 5727.67 | 5727.67 |
| live_large | 79 | 8.55 | 43.02 | 0.00 | 2726.57 | 5773.01 | 5773.01 |
| live_shared | 79 | 8.55 | 48.59 | 0.00 | 2706.72 | 5749.06 | 5749.06 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| live_shared | median_full | 14.24% (7) | 7.28% (7) |
| live_shared | live_none | 10.78% (7) | 5.22% (7) |
| live_shared | live_full | -0.63% (1) | -0.30% (1) |
| live_shared | live_large | 0.15% (4) | 0.07% (4) |
| live_full | live_none | 11.49% (7) | 5.78% (7) |
| live_full | median_full | 14.51% (7) | 7.40% (7) |

Target criterion met.

Time to feedback in ms, including restore and profile read.
Every job preserved 18 failed calls and two setup errors.

| Arm | First setup error | First failed call | First of either |
|:--|--:|--:|--:|
| median_full | 1477.86 | 1479.84 | 1477.86 |
| live_none | 1131.33 | 1044.61 | 1044.61 |
| live_full | 857.82 | 776.73 | 776.73 |
| live_large | 822.84 | 738.40 | 738.40 |
| live_shared | 816.28 | 737.28 | 737.28 |

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_full | 1.94 | 91.38 | 868.16 | 1800.23 | 8039.71 |
| live_none | 8.53 | 2.81 | 696.79 | 2258.15 | 9072.46 |
| live_full | 8.62 | 2.89 | 755.65 | 1406.24 | 6689.97 |
| live_large | 8.03 | 2.84 | 850.34 | 1744.92 | 7926.93 |
| live_shared | 8.88 | 2.85 | 1018.21 | 1670.00 | 7846.74 |
