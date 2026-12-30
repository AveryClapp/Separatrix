# D145 · index overlapped restore

Seven scouts matched 12,447 source verdicts and 35 target jobs matched 12,447 verdicts.

Median source job including telemetry and catalog 3330.39 ms. Catalog 50.48 ms. Hybrid calibration and vector write 13095.69 ms.

Median ordinary inventory 745 files, 17.22 MiB. For background arms Restore includes launch and residual overhead only. File counts exclude collisions.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_early | 301 | 14.91 | 1.78 | 1.61 | 3070.19 | 6400.58 | 19496.26 |
| live_full | 733 | 17.02 | 431.81 | 0.00 | 2842.70 | 6240.88 | 6240.88 |
| live_compact | 305 | 15.08 | 151.73 | 0.00 | 2762.90 | 6110.91 | 6110.91 |
| live_lexical | 295 | 14.76 | 1.43 | 0.00 | 2624.92 | 5955.30 | 5955.30 |
| live_early | 302 | 14.94 | 1.62 | 0.00 | 2631.22 | 5992.85 | 5992.85 |

Background medians in ms. Residual includes join, shutdown and
unattributed coordinator time. Background overlaps worker elapsed
time. Collisions show median and maximum existing destinations.

| Arm | Launch | Background | Residual | Collisions | Maximum |
|:--|--:|--:|--:|--:|--:|
| median_early | 1.47 | 222.33 | 0.28 | 4 | 4 |
| live_lexical | 1.28 | 224.33 | 0.12 | 10 | 11 |
| live_early | 1.50 | 242.97 | 0.13 | 3 | 3 |

Feedback medians in ms including launch and read, excluding join
after completion. Every target kept 18 failures and two setup errors.

| Arm | First failed call | First setup error | First of either |
|:--|--:|--:|--:|
| median_early | 1210.71 | 1189.67 | 1186.81 |
| live_full | 775.47 | 861.80 | 775.47 |
| live_compact | 595.79 | 683.97 | 595.79 |
| live_lexical | 487.67 | 575.49 | 487.67 |
| live_early | 488.04 | 581.61 | 488.04 |

Paired median savings and wins in seven blocks.

| Candidate | Control | Target | Pair | Failed call | Setup error | Either |
|:--|:--|--:|--:|--:|--:|--:|
| live_early | live_compact | 4.83% (6) | 2.12% (6) | 19.48% (7) | 16.62% (7) | 19.48% (7) |
| live_early | live_lexical | 0.09% (4) | 0.04% (4) | 1.59% (5) | 0.83% (4) | 1.59% (5) |
| live_lexical | live_compact | 4.30% (5) | 1.99% (5) | 17.65% (7) | 15.33% (7) | 17.65% (7) |
| live_early | live_full | 7.07% (7) | 3.19% (7) | 37.81% (7) | 33.21% (7) | 37.81% (7) |
| live_early | median_early | 14.34% (7) | 6.90% (7) | 60.14% (7) | 51.92% (7) | 60.01% (7) |

Overlap criterion met. Order criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_early | 2.07 | 90.33 | 949.04 | 2097.16 | 9072.29 |
| live_full | 8.95 | 3.14 | 853.29 | 1600.69 | 7105.05 |
| live_compact | 8.99 | 3.37 | 743.76 | 1810.34 | 7750.44 |
| live_lexical | 9.09 | 3.18 | 906.11 | 1691.79 | 7756.01 |
| live_early | 9.58 | 3.18 | 842.53 | 1758.55 | 7763.99 |
