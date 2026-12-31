# D173 · graph import deadlines

Seven scouts matched 2,207 source verdicts and 42 target jobs matched 2,244 verdicts.

Median source job including telemetry and catalog 3140.30 ms. Catalog 93.57 ms. Hybrid calibration and vector write 7689.60 ms.

Median ordinary inventory 1334 files, 29.62 MiB. Full restores serially. Other arms charge launch and residual time in Restore.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_robust | 523 | 24.03 | 1.48 | 0.36 | 3170.39 | 6343.77 | 14033.37 |
| elastic_full | 1214 | 27.05 | 778.18 | 0.05 | 2683.38 | 5802.69 | 5802.69 |
| elastic_quorum | 544 | 24.22 | 2.36 | 0.06 | 2116.47 | 5273.05 | 5273.05 |
| elastic_merge | 644 | 25.31 | 1.22 | 0.07 | 2078.60 | 5198.72 | 5198.72 |
| elastic_point | 632 | 25.22 | 1.39 | 0.06 | 2055.93 | 5222.45 | 5222.45 |
| elastic_robust | 532 | 24.12 | 1.43 | 0.07 | 2188.81 | 5303.07 | 5303.07 |

Background medians in ms and files. First counts modules in the
first pass, including any later invalidated. Busy counts existing
destinations at link time. Busy MiB counts their logical volumes.
All background arms offer exactly the quorum set.

| Arm | Launch | Duration | First | Busy | Busy MiB |
|:--|--:|--:|--:|--:|--:|
| median_robust | 1.40 | 536.96 | 529 | 117 | 1.24 |
| elastic_quorum | 2.33 | 483.48 | 563 | 101 | 1.11 |
| elastic_merge | 1.18 | 515.02 | 745 | 2 | 0.02 |
| elastic_point | 1.35 | 523.69 | 732 | 14 | 0.14 |
| elastic_robust | 1.38 | 501.49 | 529 | 113 | 1.20 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| elastic_robust | median_robust | 30.39% (7) | 15.14% (7) |
| elastic_robust | elastic_full | 20.11% (7) | 9.32% (7) |
| elastic_robust | elastic_quorum | -1.43% (3) | -0.57% (3) |
| elastic_robust | elastic_merge | -6.13% (0) | -2.46% (0) |
| elastic_robust | elastic_point | -5.64% (0) | -2.27% (0) |

Timely criterion missed.

Exploratory comparisons after seeing Index results. Ranges give
minimum and maximum paired savings.

| Candidate | Control | Metric | Savings | Wins | Range |
|:--|:--|:--|--:|--:|--:|
| point | merge | Target | 0.43% | 4 | -1.45% to 3.97% |
| point | merge | Pair | 0.17% | 4 | -0.57% to 1.61% |
| point | quorum | Target | 3.35% | 6 | -0.82% to 8.09% |
| point | quorum | Pair | 1.37% | 6 | -0.33% to 3.37% |
| merge | quorum | Target | 2.94% | 5 | -0.36% to 7.10% |
| merge | quorum | Pair | 1.20% | 5 | -0.14% to 2.91% |

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_robust | 0.50 | 50.15 | 1637.35 | 1519.57 | 8804.47 |
| elastic_full | 0.68 | 1.10 | 883.03 | 1036.50 | 5644.67 |
| elastic_quorum | 0.81 | 1.10 | 959.13 | 1148.79 | 6290.76 |
| elastic_merge | 0.85 | 1.09 | 900.10 | 1149.18 | 6144.96 |
| elastic_point | 0.82 | 1.07 | 904.61 | 1162.58 | 6106.84 |
| elastic_robust | 0.85 | 1.10 | 985.63 | 1180.79 | 6498.80 |
