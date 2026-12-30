# D141 · index directory restore

Seven scouts matched 12,447 source verdicts and 49 target jobs matched 12,447 verdicts.

Median source job including telemetry and catalog 3171.96 ms. Catalog 30.05 ms. Hybrid calibration and vector write 13095.56 ms.

Median ordinary inventory 745 files, 17.22 MiB. Directory and compact matched full and bound admission respectively.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_directory | 733 | 17.02 | 357.85 | 1.90 | 3193.85 | 6443.88 | 19539.44 |
| live_full | 733 | 17.02 | 444.78 | 0.00 | 2835.56 | 6010.74 | 6010.74 |
| live_directory | 733 | 17.02 | 365.15 | 0.00 | 2739.39 | 5986.31 | 5986.31 |
| live_bound | 305 | 15.08 | 162.47 | 0.00 | 2639.92 | 5809.52 | 5809.52 |
| live_compact | 305 | 15.08 | 144.22 | 0.00 | 2645.10 | 5856.40 | 5856.40 |
| live_large | 79 | 8.55 | 44.39 | 0.00 | 2830.82 | 6000.42 | 6000.42 |
| live_none | 0 | 0.00 | 0.00 | 0.00 | 3193.56 | 6363.16 | 6363.16 |

Median time to feedback including restore and profile read in ms.
Every target preserved 18 failed calls and two setup errors.

| Arm | Failed call | Setup error | Either |
|:--|--:|--:|--:|
| median_directory | 1390.60 | 1385.59 | 1382.19 |
| live_full | 771.49 | 860.66 | 771.49 |
| live_directory | 702.10 | 795.11 | 702.10 |
| live_bound | 596.03 | 681.04 | 596.03 |
| live_compact | 594.59 | 680.02 | 594.59 |
| live_large | 770.28 | 864.67 | 770.28 |
| live_none | 1069.74 | 1152.81 | 1069.74 |

Paired median savings and wins in seven blocks. A zero baseline has no ratio.

| Candidate | Control | Restore | Target | Pair | Failed call | Setup error | Either |
|:--|:--|--:|--:|--:|--:|--:|--:|
| live_directory | live_full | 11.61% (7) | 3.39% (6) | 1.58% (6) | 5.86% (6) | 5.23% (6) | 5.86% (6) |
| live_compact | live_bound | 9.73% (7) | 0.87% (4) | 0.38% (4) | 4.23% (6) | 3.47% (6) | 4.23% (6) |
| live_compact | live_directory | 58.65% (7) | 2.28% (6) | 1.01% (6) | 14.11% (7) | 12.78% (7) | 14.11% (7) |
| live_directory | median_directory | -0.30% (3) | 16.22% (7) | 8.06% (7) | 50.71% (7) | 44.77% (7) | 50.53% (7) |
| live_compact | live_large | -227.60% (0) | 8.11% (7) | 3.94% (7) | 22.27% (7) | 20.55% (7) | 22.27% (7) |
| live_compact | live_none | — | 19.21% (7) | 9.77% (7) | 45.04% (7) | 42.24% (7) | 45.04% (7) |

live_directory criterion missed. live_compact criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_directory | 1.94 | 95.53 | 881.02 | 1913.59 | 8366.03 |
| live_full | 8.45 | 3.05 | 857.87 | 1477.37 | 7096.14 |
| live_directory | 8.74 | 2.93 | 845.94 | 1499.85 | 7006.25 |
| live_bound | 8.28 | 2.84 | 986.56 | 1432.14 | 7331.62 |
| live_compact | 8.36 | 2.99 | 769.57 | 1711.76 | 7388.67 |
| live_large | 8.66 | 2.97 | 946.95 | 1947.92 | 8239.82 |
| live_none | 8.50 | 2.83 | 1070.57 | 2185.41 | 9418.06 |
