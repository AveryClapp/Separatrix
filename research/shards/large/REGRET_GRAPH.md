# D175 · graph import deadlines

Seven scouts matched 2,207 source verdicts and 42 target jobs matched 2,244 verdicts.

Median source job including telemetry and catalog 3150.05 ms. Catalog 90.07 ms. Hybrid calibration and vector write 7689.62 ms.

Median ordinary inventory 1334 files, 29.62 MiB. Full restores serially. Other arms charge launch and residual time in Restore.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_regret | 537 | 24.17 | 2.64 | 0.34 | 3332.93 | 6482.97 | 14172.59 |
| elastic_full | 1214 | 27.05 | 634.08 | 0.06 | 2573.95 | 5700.64 | 5700.64 |
| elastic_point | 632 | 25.22 | 1.44 | 0.07 | 2085.36 | 5235.54 | 5235.54 |
| elastic_merge | 644 | 25.31 | 1.21 | 0.07 | 2073.77 | 5156.65 | 5156.65 |
| elastic_regret | 537 | 24.16 | 2.45 | 0.07 | 2181.85 | 5322.83 | 5322.83 |
| single_regret | 537 | 24.17 | 2.44 | 0.08 | 2202.29 | 5398.64 | 5398.64 |

Background medians in ms and files. First counts modules in the
first pass, including any later invalidated. Busy counts existing
destinations at link time. Busy MiB counts their logical volumes.
All background arms offer exactly the quorum set.

| Arm | Launch | Duration | First | Busy | Busy MiB |
|:--|--:|--:|--:|--:|--:|
| median_regret | 2.56 | 472.53 | 529 | 111 | 1.18 |
| elastic_point | 1.39 | 458.92 | 732 | 13 | 0.10 |
| elastic_merge | 1.18 | 452.45 | 745 | 1 | 0.01 |
| elastic_regret | 2.40 | 450.49 | 529 | 108 | 1.16 |
| single_regret | 2.39 | 449.19 | 529 | 108 | 1.16 |

Worst modeled fraction of optimal on-time value. Winner shows
the rate used to generate the selected order or merge. Changes
compare the full attempted order and batch boundary to point.

| Block | Winner | Selected | Point | Merge | Changed |
|--:|:--|--:|--:|--:|:--|
| 1 | 0.4 | 91.33% | 0.93% | 0.93% | yes |
| 2 | 0.4 | 91.29% | 0.98% | 0.98% | yes |
| 3 | 0.4 | 91.28% | 0.98% | 0.98% | yes |
| 4 | 0.4 | 91.33% | 0.93% | 0.93% | yes |
| 5 | 0.4 | 91.29% | 0.92% | 0.92% | yes |
| 6 | 0.4 | 91.33% | 0.99% | 0.99% | yes |
| 7 | 0.4 | 91.36% | 0.99% | 0.99% | yes |

Single leader widths in block order 1, 1, 1, 1, 1, 1, 1.

Elastic leader widths in block order 1, 1, 1, 1, 1, 1, 1.

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| elastic_regret | median_regret | 33.96% (7) | 17.16% (7) |
| elastic_regret | elastic_full | 17.88% (6) | 7.89% (6) |
| elastic_regret | elastic_point | -2.59% (2) | -0.98% (2) |
| elastic_regret | elastic_merge | -2.56% (2) | -1.01% (2) |
| elastic_regret | single_regret | 1.37% (4) | 0.55% (4) |

Regret criterion missed.

Point versus merge repeat. Ranges give minimum and maximum paired savings.

| Candidate | Control | Metric | Savings | Wins | Range |
|:--|:--|:--|--:|--:|--:|
| point | merge | Target | -3.06% | 3 | -12.72% to 7.06% |
| point | merge | Pair | -1.22% | 3 | -5.12% to 2.96% |

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_regret | 0.50 | 47.86 | 1648.60 | 1531.00 | 9219.50 |
| elastic_full | 0.68 | 1.18 | 881.28 | 1029.17 | 5782.17 |
| elastic_point | 0.81 | 1.12 | 989.38 | 1111.98 | 6185.73 |
| elastic_merge | 0.84 | 1.10 | 924.73 | 1179.24 | 6149.01 |
| elastic_regret | 0.89 | 1.15 | 930.35 | 1222.25 | 6481.50 |
| single_regret | 0.86 | 1.14 | 961.57 | 1219.47 | 6503.47 |
