# D133 · graph cache transfer

Seven scouts matched 2,207 source verdicts and 49 target jobs matched 2,244 verdicts.

Median source job including telemetry and catalog 3081.46 ms. Catalog 58.12 ms. Hybrid calibration and vector write 7689.61 ms.

Median ordinary inventory 1334 files, 29.62 MiB. Minimum admitted size for threshold arms 14,174 bytes.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_full | 1214 | 27.05 | 806.82 | 0.32 | 3641.37 | 6715.78 | 14405.39 |
| live_none | 0 | 0.00 | 0.00 | 0.09 | 2877.56 | 6021.08 | 6021.08 |
| live_full | 1214 | 27.05 | 729.93 | 0.05 | 2657.63 | 5801.28 | 5801.28 |
| live_large | 135 | 14.27 | 77.46 | 0.06 | 2493.45 | 5658.72 | 5658.72 |
| live_bound | 492 | 23.82 | 283.00 | 0.06 | 2379.65 | 5497.65 | 5497.65 |
| live_threaded | 1214 | 27.05 | 580.01 | 0.06 | 2565.66 | 5685.11 | 5685.11 |
| live_bounded | 492 | 23.82 | 208.93 | 0.06 | 2340.87 | 5431.16 | 5431.16 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| live_bound | median_full | 34.73% (7) | 18.80% (7) |
| live_bound | live_none | 17.09% (7) | 8.24% (7) |
| live_bound | live_full | 10.70% (7) | 4.95% (7) |
| live_bound | live_large | 4.01% (6) | 1.78% (6) |
| live_threaded | live_full | 3.95% (6) | 1.81% (6) |
| live_bounded | live_threaded | 7.15% (7) | 3.20% (7) |
| live_bounded | live_bound | 3.06% (5) | 1.31% (5) |
| live_full | live_none | 7.70% (6) | 3.65% (6) |
| live_full | median_full | 26.23% (7) | 14.16% (7) |

Serial threshold criterion met.

Threaded full criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_full | 0.46 | 43.01 | 1498.20 | 1334.72 | 7837.98 |
| live_none | 1.00 | 1.06 | 1182.67 | 1753.18 | 8557.69 |
| live_full | 0.63 | 1.15 | 939.91 | 986.39 | 6006.82 |
| live_large | 0.66 | 1.10 | 1122.54 | 1309.90 | 7196.24 |
| live_bound | 0.68 | 1.08 | 1062.50 | 1063.12 | 6241.64 |
| live_threaded | 0.71 | 1.13 | 1091.15 | 950.17 | 5904.60 |
| live_bounded | 0.66 | 1.06 | 1006.07 | 1099.62 | 6253.64 |
