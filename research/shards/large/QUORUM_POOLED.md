# D171 · pooled background admission

Seven scouts matched 34,501 source verdicts and 49 target jobs matched 34,671 verdicts.

Median source job including telemetry and catalog 9469.63 ms. Catalog 48.47 ms. Hybrid calibration and vector write 37434.65 ms.

Median ordinary inventory 756 files, 17.26 MiB. Full restores serially. Other arms charge launch and residual time in Restore.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_quorum | 335 | 13.27 | 2.52 | 5.17 | 10186.67 | 19415.11 | 56849.76 |
| elastic_full | 696 | 14.86 | 425.72 | 0.06 | 8453.18 | 17823.74 | 17823.74 |
| elastic_early | 284 | 12.77 | 1.51 | 0.08 | 8217.04 | 17588.77 | 17588.77 |
| elastic_half | 337 | 13.29 | 1.54 | 0.07 | 8151.67 | 17621.30 | 17621.30 |
| elastic_quorum | 335 | 13.28 | 1.55 | 0.08 | 8145.83 | 17609.68 | 17609.68 |
| elastic_all | 424 | 13.45 | 1.57 | 0.07 | 8134.51 | 17583.47 | 17583.47 |
| single_quorum | 336 | 13.31 | 1.57 | 0.08 | 8231.76 | 17701.39 | 17701.39 |

Background medians in ms and files. Launch includes selection.
Duration overlaps worker runtime. Extras count offered files after
the core, linked extras exclude invalidations and collisions, and
busy counts extras with an existing destination. A link does not
prove that the worker used it.

| Arm | Launch | Duration | Extras | Linked extras | Busy |
|:--|--:|--:|--:|--:|--:|
| median_quorum | 1.50 | 285.59 | 115 | 51 | 61 |
| elastic_early | 1.44 | 209.44 | 0 | 0 | 0 |
| elastic_half | 1.48 | 282.52 | 118 | 54 | 61 |
| elastic_quorum | 1.49 | 276.29 | 115 | 51 | 61 |
| elastic_all | 1.51 | 483.75 | 445 | 140 | 268 |
| single_quorum | 1.52 | 267.75 | 115 | 51 | 61 |

Quorum removed a median 3 files from half. Selection changed in 7/7 blocks.

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| elastic_quorum | median_quorum | 19.22% (7) | 10.12% (7) |
| elastic_quorum | elastic_full | 3.42% (6) | 1.60% (6) |
| elastic_quorum | elastic_early | 0.60% (4) | 0.28% (4) |
| elastic_quorum | elastic_half | -0.26% (2) | -0.12% (2) |
| elastic_quorum | elastic_all | -0.14% (3) | -0.07% (3) |
| elastic_quorum | single_quorum | 1.11% (6) | 0.52% (6) |

Quorum criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_quorum | 6.30 | 232.99 | 5638.85 | 4414.68 | 28656.01 |
| elastic_full | 0.79 | 3.68 | 3985.05 | 3904.56 | 23623.73 |
| elastic_early | 0.86 | 3.64 | 4091.29 | 4042.04 | 24215.55 |
| elastic_half | 0.86 | 3.53 | 3983.67 | 4078.10 | 23998.87 |
| elastic_quorum | 0.94 | 3.69 | 4012.69 | 4056.47 | 24083.41 |
| elastic_all | 0.84 | 3.65 | 4026.72 | 4086.55 | 24034.67 |
| single_quorum | 0.79 | 3.81 | 4831.50 | 3378.36 | 24352.17 |
