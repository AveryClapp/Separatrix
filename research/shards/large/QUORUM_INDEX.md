# D168 · index background admission

Seven scouts matched 12,447 source verdicts and 42 target jobs matched 12,447 verdicts.

Median source job including telemetry and catalog 3059.02 ms. Catalog 47.17 ms. Hybrid calibration and vector write 13095.59 ms.

Median ordinary inventory 745 files, 17.22 MiB. Full restores serially. Other arms charge launch and residual time in Restore.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_quorum | 348 | 15.39 | 1.75 | 1.54 | 2820.30 | 5895.39 | 18990.98 |
| live_full | 733 | 17.02 | 443.90 | 0.00 | 2645.81 | 5724.00 | 5724.00 |
| live_early | 302 | 14.94 | 1.55 | 0.00 | 2411.54 | 5485.35 | 5485.35 |
| live_half | 355 | 15.45 | 1.59 | 0.00 | 2394.56 | 5488.25 | 5488.25 |
| live_quorum | 353 | 15.44 | 1.60 | 0.00 | 2396.17 | 5477.16 | 5477.16 |
| live_all | 328 | 15.02 | 1.59 | 0.00 | 2451.37 | 5504.45 | 5504.45 |

Background medians in ms and files. Launch includes selection.
Duration overlaps worker runtime. Extras count offered files after
the core, linked extras exclude invalidations and collisions, and
busy counts extras with an existing destination. A link does not
prove that the worker used it.

| Arm | Launch | Duration | Extras | Linked extras | Busy |
|:--|--:|--:|--:|--:|--:|
| median_quorum | 1.48 | 302.57 | 114 | 46 | 68 |
| live_early | 1.43 | 218.54 | 0 | 0 | 0 |
| live_half | 1.47 | 300.69 | 115 | 54 | 61 |
| live_quorum | 1.50 | 307.64 | 114 | 51 | 63 |
| live_all | 1.48 | 508.37 | 434 | 26 | 402 |

Quorum removed a median 1 files from half. Selection changed in 5/7 blocks.

Coordinator receipt in ms. Include launch or serial restore and
profile read. Scratch call adds scout and prior hybrid calibration
where applicable. Lag pools individual worker notices. All jobs
preserved 18 failed calls and two setup errors.

| Arm | Call | Setup | Either | Scratch call | Median lag | Max lag |
|:--|--:|--:|--:|--:|--:|--:|
| median_quorum | 1121.270 | 1116.272 | 1116.272 | 17291.952 | 0.034 | 0.113 |
| live_full | 758.125 | 839.331 | 758.125 | 3833.166 | 0.049 | 0.135 |
| live_early | 461.330 | 548.797 | 461.330 | 3520.354 | 0.047 | 0.098 |
| live_half | 446.355 | 528.891 | 446.355 | 3510.114 | 0.046 | 0.611 |
| live_quorum | 449.612 | 534.480 | 449.612 | 3515.993 | 0.050 | 0.178 |
| live_all | 484.613 | 570.531 | 484.613 | 3543.637 | 0.053 | 0.106 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair | Call |
|:--|:--|--:|--:|--:|
| live_quorum | median_quorum | 15.12% (7) | 7.14% (7) | 58.71% (7) |
| live_quorum | live_full | 10.63% (7) | 4.99% (7) | 40.97% (7) |
| live_quorum | live_early | 1.27% (6) | 0.57% (6) | 1.11% (6) |
| live_quorum | live_half | 0.48% (4) | 0.20% (4) | -0.45% (2) |
| live_quorum | live_all | 2.25% (6) | 1.00% (6) | 5.22% (7) |

Quorum criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_quorum | 1.93 | 88.08 | 851.78 | 1905.73 | 8334.83 |
| live_full | 8.69 | 2.87 | 787.67 | 1451.66 | 6634.78 |
| live_early | 8.84 | 2.91 | 756.05 | 1596.86 | 7142.35 |
| live_half | 8.84 | 2.74 | 742.12 | 1561.67 | 7089.53 |
| live_quorum | 9.01 | 2.87 | 789.21 | 1586.74 | 7064.67 |
| live_all | 8.76 | 2.93 | 738.62 | 1608.02 | 7233.16 |
