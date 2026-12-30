# D138 · pooled independent uncertainty

Seven scouts matched 34,501 source verdicts and 28 target jobs matched 34,671 verdicts.

Median source job including telemetry and catalog 9297.61 ms. Catalog 30.63 ms. Hybrid calibration and vector write 37434.31 ms.

Median ordinary inventory 756 files, 17.26 MiB. All schedulers restore the same eligible files.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_full | 696 | 14.86 | 372.40 | 4.94 | 10452.21 | 19947.86 | 57382.17 |
| live_full | 696 | 14.86 | 432.70 | 0.06 | 8710.85 | 18168.96 | 18168.96 |
| single_full | 696 | 14.86 | 441.36 | 0.05 | 8721.03 | 18138.97 | 18138.97 |
| box_full | 696 | 14.86 | 375.17 | 0.06 | 8707.55 | 18241.49 | 18241.49 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| box_full | median_full | 16.75% (7) | 8.71% (7) |
| box_full | live_full | 0.59% (4) | 0.28% (4) |
| box_full | single_full | 0.04% (4) | 0.02% (4) |
| live_full | single_full | -0.06% (3) | -0.03% (3) |
| single_full | median_full | 16.72% (7) | 8.69% (7) |
| live_full | median_full | 16.94% (7) | 8.99% (7) |

Box criterion missed.

Robust versus single criterion missed.

Changes out of seven blocks. Initial includes worker order and
striping. Plan includes subsequent queue order before claims.
Live uses robust dispatch.

| Candidate | Control | Plan | Initial | Split |
|:--|:--|--:|--:|--:|
| box | single | 7 | 2 | 0 |
| box | robust | 7 | 1 | 0 |
| robust | single | 7 | 2 | 0 |

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_full | 6.26 | 226.34 | 5659.44 | 4323.59 | 28622.47 |
| live_full | 0.66 | 4.04 | 4885.25 | 3383.26 | 24520.74 |
| single_full | 0.62 | 3.87 | 4769.75 | 3414.82 | 24577.80 |
| box_full | 0.75 | 3.90 | 4744.77 | 3486.40 | 24639.54 |
