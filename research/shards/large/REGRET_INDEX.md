# D174 · index import deadlines

Seven scouts matched 12,447 source verdicts and 35 target jobs matched 12,447 verdicts.

Median source job including telemetry and catalog 3042.70 ms. Catalog 48.60 ms. Hybrid calibration and vector write 13095.59 ms.

Median ordinary inventory 745 files, 17.22 MiB. Full restores serially. Other arms charge launch and residual time in Restore.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_regret | 342 | 15.36 | 1.82 | 1.54 | 2817.37 | 5867.96 | 18963.55 |
| live_full | 733 | 17.02 | 371.42 | 0.00 | 2579.76 | 5628.45 | 5628.45 |
| live_point | 406 | 16.11 | 1.09 | 0.00 | 2332.70 | 5335.87 | 5335.87 |
| live_merge | 418 | 16.20 | 0.96 | 0.00 | 2331.82 | 5362.41 | 5362.41 |
| live_regret | 343 | 15.37 | 1.63 | 0.00 | 2347.16 | 5390.71 | 5390.71 |

Background medians in ms and files. First counts modules in the
first pass, including any later invalidated. Busy counts existing
destinations at link time. Busy MiB counts their logical volumes.
All background arms offer exactly the quorum set.

| Arm | Launch | Duration | First | Busy | Busy MiB |
|:--|--:|--:|--:|--:|--:|
| median_regret | 1.57 | 275.21 | 292 | 77 | 0.85 |
| live_point | 0.98 | 279.25 | 412 | 13 | 0.10 |
| live_merge | 0.85 | 278.22 | 425 | 1 | 0.01 |
| live_regret | 1.51 | 275.96 | 292 | 76 | 0.84 |

Worst modeled fraction of optimal on-time value. Winner shows
the rate used to generate the selected order or merge. Changes
compare the full attempted order and batch boundary to point.

| Block | Winner | Selected | Point | Merge | Changed |
|--:|:--|--:|--:|--:|:--|
| 1 | 0.4 | 91.79% | 1.38% | 1.38% | yes |
| 2 | 0.4 | 91.79% | 1.38% | 1.38% | yes |
| 3 | 0.4 | 91.83% | 1.38% | 1.38% | yes |
| 4 | 0.4 | 91.79% | 1.38% | 1.38% | yes |
| 5 | 0.4 | 91.79% | 1.38% | 1.38% | yes |
| 6 | 0.4 | 91.79% | 1.38% | 1.38% | yes |
| 7 | 0.4 | 91.81% | 1.38% | 1.38% | yes |

Coordinator receipt in ms. Include launch or serial restore and
profile read. Scratch call adds scout and prior hybrid calibration
where applicable. Lag pools individual worker notices. All jobs
preserved 18 failed calls and two setup errors.

| Arm | Call | Setup | Either | Scratch call | Median lag | Max lag |
|:--|--:|--:|--:|--:|--:|--:|
| median_regret | 1103.623 | 1100.502 | 1100.502 | 17245.591 | 0.036 | 0.111 |
| live_full | 690.839 | 772.562 | 690.839 | 3726.384 | 0.046 | 0.135 |
| live_point | 393.088 | 476.175 | 393.088 | 3435.886 | 0.045 | 0.121 |
| live_merge | 396.214 | 477.147 | 396.214 | 3439.901 | 0.044 | 0.103 |
| live_regret | 429.192 | 513.924 | 429.192 | 3473.315 | 0.044 | 0.112 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair | Call |
|:--|:--|--:|--:|--:|
| live_regret | median_regret | 15.87% (7) | 7.56% (7) | 60.54% (7) |
| live_regret | live_full | 9.31% (7) | 4.32% (7) | 37.00% (7) |
| live_regret | live_point | -1.63% (0) | -0.71% (0) | -10.74% (0) |
| live_regret | live_merge | -1.26% (0) | -0.53% (0) | -9.37% (0) |

Regret criterion missed.

Point versus merge repeat. Ranges give minimum and maximum paired savings.

| Candidate | Control | Metric | Savings | Wins | Range |
|:--|:--|:--|--:|--:|--:|
| point | merge | Target | 0.20% | 4 | -1.65% to 1.18% |
| point | merge | Pair | 0.09% | 4 | -0.72% to 0.50% |
| point | merge | Call | 0.79% | 4 | -2.81% to 2.87% |

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_regret | 2.00 | 87.47 | 863.07 | 1887.85 | 8335.67 |
| live_full | 8.07 | 2.89 | 875.84 | 1360.95 | 6533.05 |
| live_point | 8.99 | 2.80 | 751.58 | 1528.46 | 6857.89 |
| live_merge | 9.09 | 2.89 | 714.83 | 1523.83 | 6849.84 |
| live_regret | 8.95 | 2.80 | 694.10 | 1607.14 | 6922.68 |
