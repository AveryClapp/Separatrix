# D146 · graph overlapped restore

Seven scouts matched 2,207 source verdicts and 35 target jobs matched 2,244 verdicts.

Median source job including telemetry and catalog 3372.12 ms. Catalog 89.61 ms. Hybrid calibration and vector write 7689.64 ms.

Median ordinary inventory 1334 files, 29.62 MiB. For background arms Restore includes launch and residual overhead only. File counts exclude collisions.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_early | 488 | 23.64 | 2.34 | 0.32 | 3348.54 | 6921.73 | 14611.37 |
| single_full | 1214 | 27.05 | 776.54 | 0.05 | 2869.72 | 6387.40 | 6387.40 |
| single_compact | 492 | 23.82 | 255.83 | 0.07 | 2582.31 | 6017.42 | 6017.42 |
| single_lexical | 486 | 23.65 | 2.08 | 0.09 | 2323.26 | 5748.36 | 5748.36 |
| single_early | 489 | 23.67 | 2.27 | 0.07 | 2333.07 | 5726.29 | 5726.29 |

Background medians in ms. Residual includes join, shutdown and
unattributed coordinator time. Background overlaps worker elapsed
time. Collisions show median and maximum existing destinations.

| Arm | Launch | Background | Residual | Collisions | Maximum |
|:--|--:|--:|--:|--:|--:|
| median_early | 2.25 | 400.09 | 0.08 | 4 | 4 |
| single_lexical | 2.01 | 390.40 | 0.05 | 6 | 8 |
| single_early | 2.23 | 394.53 | 0.05 | 3 | 5 |

Paired median savings and wins in seven blocks.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| single_early | single_compact | 11.78% (6) | 5.03% (6) |
| single_early | single_lexical | 0.29% (4) | 0.12% (4) |
| single_lexical | single_compact | 10.96% (6) | 4.75% (6) |
| single_early | single_full | 19.27% (7) | 8.66% (7) |
| single_early | median_early | 32.70% (7) | 16.63% (7) |

Overlap criterion met. Order criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_early | 0.53 | 50.39 | 1777.15 | 1556.99 | 9301.94 |
| single_full | 0.60 | 1.25 | 1069.08 | 1044.71 | 6198.79 |
| single_compact | 0.62 | 1.25 | 1031.08 | 1254.79 | 6879.29 |
| single_lexical | 0.81 | 1.46 | 1108.23 | 1252.65 | 6882.40 |
| single_early | 0.83 | 1.30 | 1095.72 | 1250.22 | 6916.92 |
