# D169 · graph background admission

Seven scouts matched 2,207 source verdicts and 49 target jobs matched 2,244 verdicts.

Median source job including telemetry and catalog 3112.05 ms. Catalog 91.25 ms. Hybrid calibration and vector write 7689.61 ms.

Median ordinary inventory 1334 files, 29.62 MiB. Full restores serially. Other arms charge launch and residual time in Restore.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_quorum | 543 | 24.16 | 2.42 | 0.33 | 3053.15 | 6155.45 | 13845.06 |
| elastic_full | 1214 | 27.05 | 645.74 | 0.06 | 2518.27 | 5627.84 | 5627.84 |
| elastic_early | 489 | 23.67 | 2.25 | 0.07 | 2105.30 | 5217.30 | 5217.30 |
| elastic_half | 587 | 24.63 | 2.36 | 0.08 | 2048.56 | 5179.44 | 5179.44 |
| elastic_quorum | 545 | 24.21 | 2.38 | 0.07 | 2078.94 | 5228.47 | 5228.47 |
| elastic_all | 548 | 23.91 | 2.36 | 0.07 | 2108.51 | 5220.98 | 5220.98 |
| single_quorum | 544 | 24.20 | 2.37 | 0.07 | 2169.66 | 5204.21 | 5204.21 |

Background medians in ms and files. Launch includes selection.
Duration overlaps worker runtime. Extras count offered files after
the core, linked extras exclude invalidations and collisions, and
busy counts extras with an existing destination. A link does not
prove that the worker used it.

| Arm | Launch | Duration | Extras | Linked extras | Busy |
|:--|--:|--:|--:|--:|--:|
| median_quorum | 2.33 | 430.71 | 182 | 56 | 96 |
| elastic_early | 2.21 | 327.77 | 0 | 0 | 0 |
| elastic_half | 2.31 | 465.14 | 226 | 99 | 98 |
| elastic_quorum | 2.33 | 425.38 | 182 | 56 | 96 |
| elastic_all | 2.32 | 769.32 | 771 | 61 | 661 |
| single_quorum | 2.33 | 429.04 | 182 | 56 | 93 |

Quorum removed a median 44 files from half. Selection changed in 7/7 blocks.

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| elastic_quorum | median_quorum | 31.47% (7) | 15.43% (7) |
| elastic_quorum | elastic_full | 17.21% (7) | 7.66% (7) |
| elastic_quorum | elastic_early | 0.72% (4) | 0.29% (4) |
| elastic_quorum | elastic_half | -1.12% (1) | -0.44% (1) |
| elastic_quorum | elastic_all | 1.42% (4) | 0.57% (4) |
| elastic_quorum | single_quorum | -1.06% (3) | -0.42% (3) |

Quorum criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_quorum | 0.51 | 40.92 | 1557.73 | 1465.55 | 8437.43 |
| elastic_full | 0.71 | 1.09 | 797.51 | 1066.58 | 5547.73 |
| elastic_early | 0.86 | 1.11 | 948.23 | 1210.93 | 6252.86 |
| elastic_half | 0.91 | 1.13 | 883.23 | 1164.41 | 6084.16 |
| elastic_quorum | 0.87 | 1.08 | 1002.00 | 1195.71 | 6170.86 |
| elastic_all | 0.89 | 1.08 | 898.43 | 1207.39 | 6243.06 |
| single_quorum | 0.82 | 1.13 | 934.30 | 1191.75 | 6409.52 |
