# D79 · file dispatch on conversions and windows

22078 items per comparison. All 70 timed comparisons preserved both suites. Loading took 138.66 ms. One prior job per suite cost 7076.90 ms and three each cost 21170.84 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 4.69 | 3347.83 | 3082.09 | 19166.86 | 6446.23 | 6446.23 | 6446.23 |
| bytes | 2.19 | 8.52 | 4680.29 | 2234.43 | 14733.85 | 6952.87 | 6952.87 | 6952.87 |
| median | 3.87 | 123.18 | 3413.32 | 3013.86 | 19215.64 | 6498.42 | 6637.08 | 27807.92 |
| lpt_one | 6.50 | 8.65 | 3865.35 | 1521.55 | 15831.90 | 5420.69 | 5559.35 | 12636.25 |
| adaptive | 6.62 | 8.33 | 3821.18 | 1554.71 | 15837.98 | 5420.99 | 5559.64 | 12636.55 |
| slack | 7.85 | 7.22 | 2844.28 | 3018.59 | 16142.37 | 5931.94 | 5931.94 | 5931.94 |
| static_single | 7.65 | 8.68 | 4705.97 | 2574.52 | 15011.34 | 7355.14 | 7355.14 | 7355.14 |
| stream_bytes | 0.56 | 2.48 | 3082.18 | 2452.70 | 16081.35 | 5506.13 | 5506.13 | 5506.13 |
| stream | 5.95 | 2.52 | 3498.21 | 2073.32 | 15778.78 | 5610.13 | 5610.13 | 5610.13 |
| stream_top | 6.14 | 2.54 | 3152.22 | 2381.77 | 16203.98 | 5691.61 | 5691.61 | 5691.61 |

Paired warm ratios and wins for the second method.

* cyclic / stream_top 1.137× [1.101, 1.154], 7/7 wins.
* bytes / stream_top 1.233× [1.183, 1.263], 7/7 wins.
* median / stream_top 1.151× [1.109, 1.204], 7/7 wins.
* lpt_one / stream_top 0.967× [0.917, 0.998], 0/7 wins.
* adaptive / stream_top 0.957× [0.924, 0.972], 0/7 wins.
* slack / stream_top 1.054× [1.009, 1.083], 7/7 wins.
* static_single / stream_top 1.303× [1.252, 1.327], 7/7 wins.
* stream_bytes / stream_top 0.976× [0.937, 0.997], 0/7 wins.
* stream / stream_top 0.992× [0.959, 1.026], 2/7 wins.
* median / stream 1.158× [1.152, 1.173], 7/7 wins.
* lpt_one / stream 0.965× [0.957, 1.014], 1/7 wins.
* slack / stream 1.053× [1.041, 1.103], 7/7 wins.
* stream_bytes / stream 0.983× [0.970, 0.993], 0/7 wins.

Collection times sum all file collections on the longest-running worker, included in residual.

| Method | File collections | Collection (ms) |
|:--|--:|--:|
| stream_bytes | 50 | 629.74 |
| stream | 50 | 540.86 |
| stream_top | 52 | 736.03 |

Fitted overhead was 29 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| cyclic | 3 | 66234 | 78.74 |
| bytes | 1 | 22078 | 4086.09 |
| median | 3 | 66234 | 106.69 |
| lpt_one | 1 | 22078 | 176.47 |
| adaptive | 1 | 22078 | 180.40 |
| slack | 3 | 25570 | 782.50 |
| static_single | 3 | 24034 | 4257.71 |
| stream_bytes | 1 | 22078 | 242.49 |
| stream | 1 | 22078 | 707.86 |
| stream_top | 3 | 24034 | 603.36 |
