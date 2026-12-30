# D137 · numerical independent uncertainty

Seven scouts matched 1,319 source verdicts and 28 target jobs matched 1,531 verdicts.

Median source job including telemetry and catalog 2959.06 ms. Catalog 36.27 ms. Hybrid calibration and vector write 8975.94 ms.

Median ordinary inventory 905 files, 20.41 MiB. All schedulers restore the same eligible files.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_full | 505 | 11.08 | 282.79 | 0.22 | 3051.96 | 6012.57 | 14988.51 |
| live_full | 505 | 11.08 | 292.49 | 0.03 | 2534.85 | 5469.95 | 5469.95 |
| single_full | 505 | 11.08 | 280.82 | 0.03 | 2512.35 | 5475.72 | 5475.72 |
| box_full | 505 | 11.08 | 284.74 | 0.04 | 2848.85 | 5775.92 | 5775.92 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| box_full | median_full | 8.54% (7) | 4.36% (7) |
| box_full | live_full | -11.82% (0) | -5.59% (0) |
| box_full | single_full | -13.38% (0) | -6.15% (0) |
| live_full | single_full | 0.40% (4) | 0.18% (4) |
| single_full | median_full | 17.16% (7) | 8.93% (7) |
| live_full | median_full | 16.41% (7) | 8.42% (7) |

Box criterion missed.

Robust versus single criterion missed.

Changes out of seven blocks. Initial includes worker order and
striping. Plan includes subsequent queue order before claims.
Live uses robust dispatch.

| Candidate | Control | Plan | Initial | Split |
|:--|:--|--:|--:|--:|
| box | single | 7 | 7 | 7 |
| box | robust | 7 | 7 | 7 |
| robust | single | 4 | 0 | 0 |

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_full | 0.36 | 39.69 | 1509.52 | 1230.99 | 7967.39 |
| live_full | 0.25 | 0.31 | 1219.20 | 1000.64 | 6642.36 |
| single_full | 0.25 | 0.32 | 1216.52 | 1005.22 | 6611.67 |
| box_full | 0.26 | 0.31 | 1710.99 | 781.31 | 6874.70 |
