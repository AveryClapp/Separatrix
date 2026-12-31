# D177 · mixed import deadlines

Seven scouts matched 51,741 source verdicts and 42 target jobs matched 51,911 verdicts.

Median source job including telemetry and catalog 14703.73 ms. Catalog 53.67 ms. Hybrid calibration and vector write 44629.96 ms.

Median ordinary inventory 778 files, 17.39 MiB. Full restores serially. Other arms charge launch and residual time in Restore.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_regret | 318 | 13.22 | 3.43 | 8.09 | 17283.43 | 32330.71 | 76960.66 |
| elastic_full | 703 | 14.97 | 501.69 | 0.08 | 15164.11 | 29707.81 | 29707.81 |
| elastic_point | 389 | 14.06 | 1.28 | 0.10 | 13675.77 | 28509.54 | 28509.54 |
| elastic_merge | 401 | 14.15 | 1.07 | 0.10 | 14158.36 | 28651.79 | 28651.79 |
| elastic_regret | 304 | 13.09 | 2.04 | 0.20 | 14217.86 | 28119.42 | 28119.42 |
| single_regret | 318 | 13.22 | 1.96 | 0.12 | 13759.18 | 28566.92 | 28566.92 |

Background medians in ms and files. First counts modules in the
first pass, including any later invalidated. Busy counts existing
destinations at link time. Busy MiB counts their logical volumes.
All background arms offer exactly the quorum set.

| Arm | Launch | Duration | First | Busy | Busy MiB |
|:--|--:|--:|--:|--:|--:|
| median_regret | 1.65 | 315.24 | 295 | 84 | 0.94 |
| elastic_point | 1.11 | 298.68 | 415 | 13 | 0.10 |
| elastic_merge | 0.97 | 286.32 | 428 | 1 | 0.01 |
| elastic_regret | 1.95 | 382.10 | 295 | 99 | 1.08 |
| single_regret | 1.85 | 309.75 | 295 | 84 | 0.94 |

Worst modeled fraction of optimal on-time value. Winner shows
the rate used to generate the selected order or merge. Changes
compare the full attempted order and batch boundary to point.

| Block | Winner | Selected | Point | Merge | Changed |
|--:|:--|--:|--:|--:|:--|
| 1 | 0.4 | 91.90% | 1.37% | 1.37% | yes |
| 2 | 0.4 | 91.97% | 1.37% | 1.37% | yes |
| 3 | 0.4 | 91.94% | 1.30% | 1.30% | yes |
| 4 | 0.4 | 91.94% | 1.30% | 1.30% | yes |
| 5 | 0.4 | 91.92% | 1.37% | 1.37% | yes |
| 6 | 0.4 | 91.93% | 1.37% | 1.37% | yes |
| 7 | 0.4 | 91.93% | 1.30% | 1.30% | yes |

Single leader widths in block order 3, 3, 3, 1, 3, 3, 3.

Elastic leader widths in block order 2, 2, 2, 2, 2, 2, 2.

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| elastic_regret | median_regret | 22.56% (7) | 11.86% (7) |
| elastic_regret | elastic_full | 5.54% (5) | 2.91% (5) |
| elastic_regret | elastic_point | -1.43% (3) | -0.65% (3) |
| elastic_regret | elastic_merge | 0.37% (4) | 0.19% (4) |
| elastic_regret | single_regret | 0.83% (5) | 0.40% (5) |

Regret criterion missed.

Point versus merge repeat. Ranges give minimum and maximum paired savings.

| Candidate | Control | Metric | Savings | Wins | Range |
|:--|:--|:--|--:|--:|--:|
| point | merge | Target | -2.14% | 3 | -9.21% to 4.98% |
| point | merge | Pair | -1.03% | 3 | -4.57% to 2.34% |

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_regret | 9.61 | 366.95 | 8952.46 | 8090.72 | 47087.64 |
| elastic_full | 1.39 | 8.58 | 6642.66 | 7851.72 | 43231.90 |
| elastic_point | 1.80 | 8.02 | 5950.89 | 7592.07 | 40398.07 |
| elastic_merge | 1.95 | 7.93 | 6326.74 | 7139.62 | 41820.76 |
| elastic_regret | 2.20 | 7.88 | 6064.34 | 8162.25 | 41998.12 |
| single_regret | 1.73 | 7.37 | 7078.87 | 6514.70 | 40807.99 |
