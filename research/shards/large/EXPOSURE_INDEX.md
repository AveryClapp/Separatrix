# D139 · index dependency exposure

Seven scouts matched 12,447 source verdicts and 35 target jobs matched 12,447 verdicts.

Median source job including telemetry and catalog 3164.31 ms. Catalog 31.82 ms. Hybrid calibration and vector write 13095.68 ms.

Median ordinary inventory 745 files, 17.22 MiB. All schedulers restore the same eligible files.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_full | 733 | 17.02 | 387.73 | 1.57 | 3212.14 | 6421.95 | 19517.63 |
| live_full | 733 | 17.02 | 411.38 | 0.00 | 2764.62 | 5924.17 | 5924.17 |
| count_full | 733 | 17.02 | 389.97 | 0.05 | 2745.99 | 5916.68 | 5916.68 |
| point_full | 733 | 17.02 | 390.06 | 0.05 | 2738.33 | 5909.03 | 5909.03 |
| upper_full | 733 | 17.02 | 416.51 | 0.05 | 2753.34 | 5985.59 | 5985.59 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| upper_full | median_full | 13.55% (7) | 6.82% (7) |
| upper_full | live_full | 0.22% (4) | 0.10% (4) |
| upper_full | count_full | -0.86% (2) | -0.39% (2) |
| upper_full | point_full | 0.55% (4) | 0.26% (4) |
| live_full | median_full | 14.02% (7) | 7.07% (7) |

Time to feedback in ms, including restore and profile read.
Every job preserved 18 failed calls and two setup errors.

| Arm | First setup error | First failed call | First of either |
|:--|--:|--:|--:|
| median_full | 1436.48 | 1444.40 | 1436.48 |
| live_full | 838.74 | 745.93 | 745.93 |
| count_full | 802.70 | 714.62 | 714.62 |
| point_full | 716.85 | 712.48 | 712.48 |
| upper_full | 739.05 | 741.58 | 739.05 |

Paired feedback savings and wins out of seven.

| Candidate | Control | First failed call | First of either |
|:--|:--|--:|--:|
| upper_full | median_full | 48.56% (7) | 48.42% (7) |
| upper_full | live_full | -0.72% (3) | -0.53% (3) |
| upper_full | count_full | -4.21% (2) | -4.21% (2) |
| upper_full | point_full | -3.57% (1) | -3.46% (1) |
| live_full | median_full | 48.59% (7) | 48.29% (7) |

Upper criterion missed.

Diagnostic only. Initial counts files by their assignment before
claims. Changes compare the unordered initial set to fixture.
Failed cases count all failed calls in the initial files, using
outcomes only for evaluation. Dispatch to failure excludes restore
and profile read. Times and case counts are medians.

| Policy | Changed blocks | Failed cases | Dispatch to failure (ms) |
|:--|--:|--:|--:|
| live | 0 | 18 | 334.58 |
| count | 0 | 18 | 323.59 |
| point | 7 | 10 | 320.06 |
| upper | 7 | 10 | 325.01 |

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_full | 2.08 | 91.99 | 915.07 | 1846.19 | 8287.93 |
| live_full | 8.59 | 3.03 | 780.46 | 1535.70 | 6933.20 |
| count_full | 0.46 | 2.91 | 818.73 | 1495.65 | 6908.65 |
| point_full | 0.57 | 3.03 | 789.15 | 1561.73 | 6952.09 |
| upper_full | 0.54 | 3.00 | 807.14 | 1497.31 | 6911.17 |
