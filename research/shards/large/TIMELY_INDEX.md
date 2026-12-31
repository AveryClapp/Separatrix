# D172 · index import deadlines

Seven scouts matched 12,447 source verdicts and 42 target jobs matched 12,447 verdicts.

Median source job including telemetry and catalog 3115.58 ms. Catalog 49.24 ms. Hybrid calibration and vector write 13095.60 ms.

Median ordinary inventory 745 files, 17.22 MiB. Full restores serially. Other arms charge launch and residual time in Restore.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_robust | 333 | 15.26 | 1.24 | 1.55 | 2884.20 | 6005.77 | 19101.37 |
| live_full | 733 | 17.02 | 439.84 | 0.00 | 2751.67 | 5867.25 | 5867.25 |
| live_quorum | 348 | 15.39 | 1.63 | 0.00 | 2456.19 | 5541.72 | 5541.72 |
| live_merge | 418 | 16.20 | 0.97 | 0.00 | 2446.49 | 5563.02 | 5563.02 |
| live_point | 406 | 16.11 | 1.10 | 0.00 | 2410.12 | 5522.30 | 5522.30 |
| live_robust | 340 | 15.33 | 1.09 | 0.00 | 2425.34 | 5566.73 | 5566.73 |

Background medians in ms and files. First counts modules in the
first pass, including any later invalidated. Busy counts existing
destinations at link time. Busy MiB counts their logical volumes.
All background arms offer exactly the quorum set.

| Arm | Launch | Duration | First | Busy | Busy MiB |
|:--|--:|--:|--:|--:|--:|
| median_robust | 0.97 | 312.66 | 292 | 86 | 0.96 |
| live_quorum | 1.54 | 309.46 | 311 | 71 | 0.83 |
| live_merge | 0.86 | 329.94 | 425 | 1 | 0.01 |
| live_point | 0.99 | 317.09 | 412 | 13 | 0.10 |
| live_robust | 0.97 | 317.03 | 292 | 80 | 0.89 |

Coordinator receipt in ms. Include launch or serial restore and
profile read. Scratch call adds scout and prior hybrid calibration
where applicable. Lag pools individual worker notices. All jobs
preserved 18 failed calls and two setup errors.

| Arm | Call | Setup | Either | Scratch call | Median lag | Max lag |
|:--|--:|--:|--:|--:|--:|--:|
| median_robust | 1164.088 | 1155.450 | 1155.450 | 17363.800 | 0.034 | 0.110 |
| live_full | 769.111 | 851.505 | 769.111 | 3886.234 | 0.053 | 0.244 |
| live_quorum | 454.390 | 542.650 | 454.390 | 3570.795 | 0.046 | 0.119 |
| live_merge | 442.190 | 529.730 | 442.190 | 3560.572 | 0.045 | 0.114 |
| live_point | 415.106 | 501.829 | 415.106 | 3531.635 | 0.044 | 0.099 |
| live_robust | 461.965 | 546.134 | 461.965 | 3562.677 | 0.048 | 0.116 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair | Call |
|:--|:--|--:|--:|--:|
| live_robust | median_robust | 15.91% (7) | 7.65% (7) | 60.44% (7) |
| live_robust | live_full | 11.63% (7) | 5.44% (7) | 40.22% (7) |
| live_robust | live_quorum | 0.66% (4) | 0.29% (4) | -1.67% (3) |
| live_robust | live_merge | -0.92% (3) | -0.40% (3) | -4.47% (1) |
| live_robust | live_point | -0.86% (2) | -0.37% (2) | -7.86% (1) |

Timely criterion missed.

Exploratory comparisons after seeing Index results. Ranges give
minimum and maximum paired savings.

| Candidate | Control | Metric | Savings | Wins | Range |
|:--|:--|:--|--:|--:|--:|
| point | merge | Target | 1.37% | 4 | -0.50% to 2.04% |
| point | merge | Pair | 0.60% | 4 | -0.22% to 0.90% |
| point | merge | Call | 3.14% | 5 | -5.62% to 7.70% |
| point | quorum | Target | 0.55% | 5 | -3.77% to 3.45% |
| point | quorum | Pair | 0.24% | 5 | -1.64% to 1.53% |
| point | quorum | Call | 6.83% | 6 | -2.48% to 9.38% |
| merge | quorum | Target | 0.02% | 4 | -3.30% to 2.71% |
| merge | quorum | Pair | 0.01% | 4 | -1.43% to 1.20% |
| merge | quorum | Call | 2.97% | 7 | 1.61% to 8.20% |

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_robust | 1.97 | 93.25 | 853.01 | 1982.58 | 8527.36 |
| live_full | 8.77 | 2.97 | 793.03 | 1464.07 | 6759.36 |
| live_quorum | 8.94 | 2.98 | 758.96 | 1672.60 | 7224.74 |
| live_merge | 9.16 | 3.08 | 877.34 | 1555.47 | 7208.44 |
| live_point | 9.01 | 2.96 | 775.82 | 1619.81 | 7098.93 |
| live_robust | 8.93 | 2.95 | 709.75 | 1697.60 | 7167.52 |
