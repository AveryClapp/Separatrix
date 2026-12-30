# D153 · index JUnit event fusion

Seven scouts matched 12,447 source verdicts and 28 target jobs matched 12,447 verdicts.

Median source job including telemetry and catalog 3141.46 ms. Catalog 30.92 ms. Hybrid calibration and vector write 13095.60 ms.

Median ordinary inventory 745 files, 17.22 MiB. All arms admitted identical files per block. Median denotes individual hybrid.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_stock | 305 | 15.08 | 150.97 | 1.66 | 3055.06 | 6219.92 | 19315.51 |
| median_fused | 305 | 15.08 | 148.83 | 1.62 | 2963.69 | 6119.23 | 19214.83 |
| live_stock | 305 | 15.08 | 147.97 | 0.00 | 2644.66 | 5786.12 | 5786.12 |
| live_fused | 305 | 15.08 | 151.65 | 0.00 | 2580.32 | 5743.83 | 5743.83 |

Median case counts and summed XML validation time over three workers.
Validation runs in the coordinator and is included in target wall.

| Arm | Cases | Fused triples | XML check (ms) |
|:--|--:|--:|--:|
| median_stock | 12447 | 0 | 21.51 |
| median_fused | 12447 | 12054 | 21.37 |
| live_stock | 12447 | 0 | 20.73 |
| live_fused | 12447 | 12054 | 34.58 |

Median feedback in ms including profile read and restore.
All targets reproduced 18 failed calls and two setup errors.

| Arm | Failed call | Setup error | Either |
|:--|--:|--:|--:|
| median_stock | 1286.74 | 1282.96 | 1282.96 |
| median_fused | 1262.18 | 1257.11 | 1257.11 |
| live_stock | 580.12 | 664.47 | 580.12 |
| live_fused | 593.27 | 682.35 | 593.27 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair | Failed call | Setup error | Either |
|:--|:--|--:|--:|--:|--:|--:|
| live_fused | live_stock | 2.71% (7) | 1.24% (7) | -2.29% (2) | -2.22% (2) | -2.29% (2) |
| median_fused | median_stock | 3.09% (7) | 1.54% (7) | 2.37% (6) | 2.18% (5) | 2.37% (5) |
| live_stock | median_stock | 14.09% (7) | 6.97% (7) | 54.99% (7) | 48.00% (7) | 54.85% (7) |
| live_fused | median_fused | 12.96% (7) | 6.16% (7) | 53.08% (7) | 45.72% (7) | 52.87% (7) |

Live panel criterion met.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_stock | 2.01 | 88.99 | 892.98 | 1958.63 | 8544.41 |
| median_fused | 2.03 | 83.12 | 862.85 | 1907.37 | 8294.15 |
| live_stock | 8.72 | 2.96 | 804.68 | 1622.63 | 7268.92 |
| live_fused | 8.66 | 3.03 | 689.69 | 1681.71 | 7141.88 |
