# D134 · numerical cache transfer

Seven scouts matched 1,319 source verdicts and 49 target jobs matched 1,531 verdicts.

Median source job including telemetry and catalog 2989.32 ms. Catalog 37.43 ms. Hybrid calibration and vector write 8975.93 ms.

Median ordinary inventory 905 files, 20.41 MiB. Minimum admitted size for threshold arms 14,174 bytes.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_full | 505 | 11.08 | 303.84 | 0.21 | 3094.82 | 6045.33 | 15021.27 |
| live_none | 0 | 0.00 | 0.00 | 0.06 | 2699.65 | 5655.04 | 5655.04 |
| live_full | 505 | 11.08 | 326.69 | 0.04 | 2522.91 | 5517.93 | 5517.93 |
| live_large | 60 | 5.36 | 38.37 | 0.03 | 2550.02 | 5487.31 | 5487.31 |
| live_bound | 212 | 9.68 | 122.36 | 0.03 | 2371.11 | 5320.78 | 5320.78 |
| live_threaded | 505 | 11.08 | 239.37 | 0.04 | 2497.42 | 5408.94 | 5408.94 |
| live_bounded | 212 | 9.68 | 94.56 | 0.04 | 2444.49 | 5413.32 | 5413.32 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| live_bound | median_full | 22.05% (7) | 11.27% (7) |
| live_bound | live_none | 12.54% (7) | 5.91% (7) |
| live_bound | live_full | 6.02% (6) | 2.79% (6) |
| live_bound | live_large | 5.12% (6) | 2.36% (6) |
| live_threaded | live_full | 1.01% (6) | 0.47% (6) |
| live_bounded | live_threaded | 2.61% (4) | 1.21% (4) |
| live_bounded | live_bound | -3.06% (2) | -1.34% (2) |
| live_full | live_none | 9.25% (7) | 4.45% (7) |
| live_full | median_full | 18.30% (7) | 9.31% (7) |

Serial threshold criterion met.

Threaded full criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_full | 0.34 | 42.44 | 1518.95 | 1250.96 | 8040.79 |
| live_none | 0.30 | 0.31 | 1174.15 | 1497.08 | 8024.36 |
| live_full | 0.25 | 0.32 | 1210.65 | 1007.37 | 6535.03 |
| live_large | 0.23 | 0.31 | 1234.55 | 1274.57 | 7469.43 |
| live_bound | 0.24 | 0.32 | 1211.78 | 1093.41 | 6633.82 |
| live_threaded | 0.25 | 0.31 | 1234.91 | 1016.87 | 6680.84 |
| live_bounded | 0.25 | 0.32 | 1237.38 | 1092.60 | 7015.93 |
