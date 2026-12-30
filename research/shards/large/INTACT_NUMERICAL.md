# D140 · numerical split ablation

Seven scouts matched 1,319 source verdicts and 28 target jobs matched 1,531 verdicts.

Median source job including telemetry and catalog 2906.06 ms. Catalog 36.25 ms. Hybrid calibration and vector write 8975.93 ms.

Median ordinary inventory 905 files, 20.41 MiB. All schedulers restore the same eligible files.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_full | 505 | 11.08 | 329.17 | 0.22 | 3155.10 | 6072.16 | 15048.09 |
| single_full | 505 | 11.08 | 282.16 | 0.04 | 2489.51 | 5493.00 | 5493.00 |
| box_full | 505 | 11.08 | 296.40 | 0.03 | 2845.28 | 5767.95 | 5767.95 |
| intact_full | 505 | 11.08 | 283.21 | 0.04 | 2576.98 | 5546.23 | 5546.23 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| intact_full | median_full | 17.11% (7) | 8.57% (7) |
| intact_full | single_full | -4.02% (1) | -1.85% (1) |
| intact_full | box_full | 5.91% (7) | 2.94% (7) |
| box_full | single_full | -12.42% (0) | -5.63% (0) |
| single_full | median_full | 19.35% (7) | 9.81% (7) |
| box_full | median_full | 9.33% (7) | 4.84% (7) |

Intact criterion missed.

Split differed in 7/7 blocks. Paired median reduction in longest minus mean worker duration 179.34 ms.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_full | 0.35 | 38.91 | 1615.43 | 1233.91 | 8261.85 |
| single_full | 0.23 | 0.32 | 1235.46 | 983.30 | 6566.96 |
| box_full | 0.24 | 0.33 | 1744.92 | 775.12 | 7000.97 |
| intact_full | 0.24 | 0.31 | 1290.02 | 998.19 | 6811.40 |
