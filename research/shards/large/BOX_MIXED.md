# D135 · mixed independent uncertainty

Seven scouts matched 51,741 source verdicts and 28 target jobs matched 51,911 verdicts.

Median source job including telemetry and catalog 13184.14 ms. Catalog 33.51 ms. Hybrid calibration and vector write 44629.72 ms.

Median ordinary inventory 778 files, 17.39 MiB. All schedulers restore the same eligible files.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_full | 703 | 14.97 | 440.99 | 8.02 | 16043.26 | 29323.03 | 73952.75 |
| live_full | 703 | 14.97 | 570.09 | 0.10 | 12702.83 | 26272.20 | 26272.20 |
| single_full | 703 | 14.97 | 422.82 | 0.08 | 12565.17 | 25756.37 | 25756.37 |
| box_full | 703 | 14.97 | 445.04 | 0.08 | 12823.60 | 26346.00 | 26346.00 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| box_full | median_full | 20.04% (7) | 10.80% (7) |
| box_full | live_full | -3.27% (2) | -1.59% (2) |
| box_full | single_full | -2.93% (0) | -1.43% (0) |
| live_full | single_full | -0.17% (3) | -0.08% (3) |
| single_full | median_full | 21.64% (7) | 11.88% (7) |
| live_full | median_full | 21.29% (7) | 11.72% (7) |

Box criterion missed.

Robust versus single criterion missed.

Changes out of seven blocks. Initial includes worker order and
striping. Plan includes subsequent queue order before claims.
Live uses robust dispatch.

| Candidate | Control | Plan | Initial | Split |
|:--|:--|--:|--:|--:|
| box | single | 7 | 7 | 2 |
| box | robust | 7 | 7 | 2 |
| robust | single | 7 | 0 | 0 |

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_full | 9.38 | 325.07 | 8183.87 | 7224.64 | 42633.48 |
| live_full | 1.29 | 6.37 | 6378.63 | 5853.99 | 35879.73 |
| single_full | 1.23 | 6.47 | 6155.31 | 6018.31 | 36040.93 |
| box_full | 1.31 | 6.51 | 6767.19 | 5630.54 | 36801.19 |
