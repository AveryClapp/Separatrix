# D170 · numerical background admission

Seven scouts matched 1,319 source verdicts and 49 target jobs matched 1,531 verdicts.

Median source job including telemetry and catalog 2990.76 ms. Catalog 59.42 ms. Hybrid calibration and vector write 8975.94 ms.

Median ordinary inventory 905 files, 20.41 MiB. Full restores serially. Other arms charge launch and residual time in Restore.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_quorum | 237 | 9.77 | 1.83 | 0.23 | 2870.33 | 5843.86 | 14819.80 |
| elastic_full | 505 | 11.08 | 325.08 | 0.03 | 2479.55 | 5464.27 | 5464.27 |
| elastic_early | 208 | 9.51 | 1.68 | 0.06 | 2333.42 | 5324.59 | 5324.59 |
| elastic_half | 235 | 9.77 | 1.73 | 0.05 | 2321.66 | 5421.66 | 5421.66 |
| elastic_quorum | 236 | 9.77 | 1.79 | 0.05 | 2238.35 | 5234.11 | 5234.11 |
| elastic_all | 224 | 9.58 | 1.75 | 0.05 | 2352.82 | 5363.09 | 5363.09 |
| single_quorum | 236 | 9.73 | 1.76 | 0.05 | 2310.49 | 5294.49 | 5294.49 |

Background medians in ms and files. Launch includes selection.
Duration overlaps worker runtime. Extras count offered files after
the core, linked extras exclude invalidations and collisions, and
busy counts extras with an existing destination. A link does not
prove that the worker used it.

| Arm | Launch | Duration | Extras | Linked extras | Busy |
|:--|--:|--:|--:|--:|--:|
| median_quorum | 1.74 | 225.79 | 123 | 28 | 55 |
| elastic_early | 1.64 | 159.70 | 0 | 0 | 0 |
| elastic_half | 1.69 | 230.11 | 141 | 26 | 59 |
| elastic_quorum | 1.75 | 228.18 | 123 | 28 | 55 |
| elastic_all | 1.71 | 389.81 | 515 | 16 | 277 |
| single_quorum | 1.72 | 227.44 | 123 | 29 | 54 |

Quorum removed a median 18 files from half. Selection changed in 7/7 blocks.

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| elastic_quorum | median_quorum | 21.07% (7) | 10.23% (7) |
| elastic_quorum | elastic_full | 8.08% (6) | 3.62% (6) |
| elastic_quorum | elastic_early | 3.38% (5) | 1.47% (5) |
| elastic_quorum | elastic_half | 1.43% (4) | 0.62% (4) |
| elastic_quorum | elastic_all | 1.22% (4) | 0.53% (4) |
| elastic_quorum | single_quorum | -0.13% (3) | -0.06% (3) |

Quorum criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_quorum | 0.40 | 41.56 | 1522.09 | 1329.54 | 8264.90 |
| elastic_full | 0.27 | 0.31 | 1169.73 | 979.82 | 6392.61 |
| elastic_early | 0.36 | 0.32 | 1220.41 | 1106.94 | 6909.77 |
| elastic_half | 0.36 | 0.33 | 1221.32 | 1099.99 | 6901.53 |
| elastic_quorum | 0.36 | 0.31 | 1129.41 | 1105.63 | 6657.37 |
| elastic_all | 0.37 | 0.31 | 1220.08 | 1110.06 | 6982.44 |
| single_quorum | 0.32 | 0.31 | 1206.90 | 1107.90 | 6866.96 |
