# D136 · graph independent uncertainty

Seven scouts matched 2,207 source verdicts and 28 target jobs matched 2,244 verdicts.

Median source job including telemetry and catalog 3037.98 ms. Catalog 55.88 ms. Hybrid calibration and vector write 7689.59 ms.

Median ordinary inventory 1334 files, 29.62 MiB. All schedulers restore the same eligible files.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_full | 1214 | 27.05 | 646.79 | 0.32 | 3569.28 | 6562.19 | 14251.78 |
| live_full | 1214 | 27.05 | 641.48 | 0.06 | 2574.88 | 5642.80 | 5642.80 |
| single_full | 1214 | 27.05 | 640.80 | 0.05 | 2527.74 | 5627.06 | 5627.06 |
| box_full | 1214 | 27.05 | 639.82 | 0.05 | 2645.51 | 5687.30 | 5687.30 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| box_full | median_full | 26.13% (7) | 13.82% (7) |
| box_full | live_full | -1.76% (1) | -0.79% (1) |
| box_full | single_full | -1.29% (2) | -0.59% (2) |
| live_full | single_full | -2.48% (3) | -1.11% (3) |
| single_full | median_full | 27.12% (7) | 14.43% (7) |
| live_full | median_full | 27.92% (7) | 15.35% (7) |

Box criterion missed.

Robust versus single criterion missed.

Changes out of seven blocks. Initial includes worker order and
striping. Plan includes subsequent queue order before claims.
Live uses robust dispatch.

| Candidate | Control | Plan | Initial | Split |
|:--|:--|--:|--:|--:|
| box | single | 7 | 7 | 7 |
| box | robust | 7 | 7 | 7 |
| robust | single | 7 | 0 | 0 |

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_full | 0.46 | 48.34 | 1543.18 | 1331.39 | 8025.01 |
| live_full | 0.63 | 1.09 | 903.88 | 1041.54 | 5662.73 |
| single_full | 0.71 | 1.08 | 879.58 | 1031.94 | 5597.03 |
| box_full | 0.64 | 1.05 | 1029.23 | 874.29 | 5739.25 |
