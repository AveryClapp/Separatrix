# D155 · pooled JUnit event fusion

Seven scouts matched 34,501 source verdicts and 28 target jobs matched 34,671 verdicts.

Median source job including telemetry and catalog 10003.39 ms. Catalog 31.31 ms. Hybrid calibration and vector write 37434.45 ms.

Median ordinary inventory 756 files, 17.26 MiB. All arms admitted identical files per block. Median denotes individual hybrid.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_stock | 288 | 12.94 | 147.16 | 4.97 | 10832.23 | 21063.11 | 58497.57 |
| median_fused | 288 | 12.94 | 159.90 | 5.42 | 10536.26 | 20508.23 | 57942.68 |
| single_stock | 288 | 12.94 | 145.74 | 0.08 | 9048.30 | 19103.67 | 19103.67 |
| single_fused | 288 | 12.94 | 156.75 | 0.07 | 8942.67 | 18907.54 | 18907.54 |

Median case counts and summed XML validation time over three workers.
Validation runs in the coordinator and is included in target wall.

| Arm | Cases | Fused triples | XML check (ms) |
|:--|--:|--:|--:|
| median_stock | 34671 | 0 | 68.30 |
| median_fused | 34671 | 33396 | 67.19 |
| single_stock | 34671 | 0 | 147.96 |
| single_fused | 34671 | 33396 | 194.38 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| single_fused | single_stock | 1.17% (4) | 0.56% (4) |
| median_fused | median_stock | 2.08% (5) | 1.09% (5) |
| single_stock | median_stock | 15.62% (7) | 8.04% (7) |
| single_fused | median_fused | 15.69% (6) | 8.12% (6) |

Live panel criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_stock | 6.65 | 219.11 | 5997.38 | 4510.36 | 30091.75 |
| median_fused | 6.33 | 216.96 | 5887.56 | 4345.82 | 29182.82 |
| single_stock | 0.70 | 4.38 | 5012.59 | 3768.63 | 26244.40 |
| single_fused | 0.67 | 4.24 | 5242.10 | 3410.10 | 25849.28 |
