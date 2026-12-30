# D130 · graph cache transfer

Seven scouts matched 2,207 source verdicts and 35 target jobs matched 2,244 verdicts.

Median source job including telemetry and catalog 3075.91 ms. Catalog 57.98 ms. Hybrid calibration and vector write 7689.60 ms.

Median ordinary inventory 1334 files, 29.62 MiB. Half-budget selections differed in 7/7 blocks.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_full | 1214 | 27.05 | 761.48 | 0.33 | 3582.93 | 6726.59 | 14416.19 |
| live_none | 0 | 0.00 | 0.00 | 0.09 | 2885.86 | 6021.73 | 6021.73 |
| live_full | 1214 | 27.05 | 779.19 | 0.06 | 2702.52 | 5780.95 | 5780.95 |
| live_large | 135 | 14.27 | 76.12 | 0.06 | 2541.99 | 5668.89 | 5668.89 |
| live_shared | 225 | 12.96 | 129.34 | 0.06 | 2441.09 | 5493.38 | 5493.38 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| live_shared | median_full | 31.82% (7) | 17.12% (7) |
| live_shared | live_none | 15.63% (7) | 7.56% (7) |
| live_shared | live_full | 8.87% (7) | 4.10% (7) |
| live_shared | live_large | 3.56% (7) | 1.61% (7) |
| live_full | live_none | 6.25% (7) | 2.91% (7) |
| live_full | median_full | 25.09% (7) | 13.55% (7) |

Target criterion met.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_full | 0.48 | 45.49 | 1482.59 | 1318.57 | 7772.40 |
| live_none | 0.70 | 1.09 | 1217.83 | 1652.44 | 8619.86 |
| live_full | 0.70 | 1.12 | 906.40 | 1022.57 | 5739.58 |
| live_large | 0.70 | 1.11 | 1119.36 | 1333.09 | 7282.58 |
| live_shared | 0.66 | 1.05 | 1203.57 | 1133.37 | 6808.15 |
