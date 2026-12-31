# D176 · numerical import deadlines

Seven scouts matched 1,319 source verdicts and 42 target jobs matched 1,531 verdicts.

Median source job including telemetry and catalog 3037.04 ms. Catalog 60.36 ms. Hybrid calibration and vector write 8975.92 ms.

Median ordinary inventory 905 files, 20.41 MiB. Full restores serially. Other arms charge launch and residual time in Restore.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_regret | 228 | 9.74 | 1.85 | 0.24 | 2867.32 | 5873.46 | 14849.38 |
| elastic_full | 505 | 11.08 | 293.07 | 0.04 | 2523.91 | 5706.95 | 5706.95 |
| elastic_point | 280 | 10.36 | 1.16 | 0.06 | 2249.88 | 5336.13 | 5336.13 |
| elastic_merge | 292 | 10.45 | 1.02 | 0.05 | 2351.04 | 5388.07 | 5388.07 |
| elastic_regret | 228 | 9.74 | 1.84 | 0.05 | 2401.37 | 5534.97 | 5534.97 |
| single_regret | 228 | 9.74 | 1.95 | 0.06 | 2347.25 | 5377.91 | 5377.91 |

Background medians in ms and files. First counts modules in the
first pass, including any later invalidated. Busy counts existing
destinations at link time. Busy MiB counts their logical volumes.
All background arms offer exactly the quorum set.

| Arm | Launch | Duration | First | Busy | Busy MiB |
|:--|--:|--:|--:|--:|--:|
| median_regret | 1.77 | 223.72 | 357 | 67 | 0.75 |
| elastic_point | 1.12 | 219.26 | 500 | 15 | 0.14 |
| elastic_merge | 0.98 | 219.41 | 513 | 3 | 0.05 |
| elastic_regret | 1.80 | 217.18 | 357 | 67 | 0.76 |
| single_regret | 1.91 | 224.94 | 357 | 67 | 0.76 |

Worst modeled fraction of optimal on-time value. Winner shows
the rate used to generate the selected order or merge. Changes
compare the full attempted order and batch boundary to point.

| Block | Winner | Selected | Point | Merge | Changed |
|--:|:--|--:|--:|--:|:--|
| 1 | 0.4 | 91.60% | 1.27% | 1.27% | yes |
| 2 | 0.4 | 91.61% | 1.19% | 1.19% | yes |
| 3 | 0.4 | 91.65% | 1.19% | 1.19% | yes |
| 4 | 0.4 | 91.64% | 1.19% | 1.19% | yes |
| 5 | 0.4 | 91.61% | 1.19% | 1.19% | yes |
| 6 | 0.4 | 91.25% | 1.18% | 1.18% | yes |
| 7 | 0.4 | 91.61% | 1.35% | 1.35% | yes |

Single leader widths in block order 1, 1, 1, 1, 1, 1, 1.

Elastic leader widths in block order 1, 1, 1, 1, 1, 1, 1.

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| elastic_regret | median_regret | 14.81% (7) | 7.15% (7) |
| elastic_regret | elastic_full | 3.70% (7) | 1.64% (7) |
| elastic_regret | elastic_point | -6.73% (0) | -2.81% (0) |
| elastic_regret | elastic_merge | -7.05% (1) | -3.24% (1) |
| elastic_regret | single_regret | -6.51% (1) | -2.78% (1) |

Regret criterion missed.

Point versus merge repeat. Ranges give minimum and maximum paired savings.

| Candidate | Control | Metric | Savings | Wins | Range |
|:--|:--|:--|--:|--:|--:|
| point | merge | Target | 4.14% | 4 | -5.40% to 21.61% |
| point | merge | Pair | 1.65% | 4 | -2.27% to 10.47% |

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_regret | 0.38 | 46.80 | 1532.64 | 1322.93 | 8248.99 |
| elastic_full | 0.29 | 0.33 | 1242.75 | 1014.41 | 6659.85 |
| elastic_point | 0.37 | 0.33 | 1208.58 | 1053.71 | 6712.42 |
| elastic_merge | 0.37 | 0.33 | 1292.08 | 1077.44 | 6968.20 |
| elastic_regret | 0.36 | 0.33 | 1326.21 | 1119.35 | 7130.48 |
| single_regret | 0.34 | 0.31 | 1246.03 | 1102.75 | 6981.71 |
