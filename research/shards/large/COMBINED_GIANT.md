# D80 · file dispatch on arithmetic and time

29934 items per comparison. All 70 timed comparisons preserved both suites. Loading took 210.93 ms. One prior job per suite cost 12140.38 ms and three each cost 36580.01 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 6.46 | 5297.95 | 3497.48 | 25857.79 | 8865.18 | 8865.18 | 8865.18 |
| bytes | 3.12 | 10.46 | 8485.34 | 3244.67 | 18311.76 | 11820.55 | 11820.55 | 11820.55 |
| median | 6.15 | 180.72 | 4936.14 | 3583.05 | 25458.78 | 8611.03 | 8821.96 | 45401.97 |
| lpt_one | 9.30 | 10.17 | 7563.45 | 1975.87 | 19531.50 | 9598.52 | 9809.44 | 21949.82 |
| adaptive | 11.78 | 11.61 | 4482.26 | 2953.23 | 21772.47 | 7479.78 | 7690.70 | 19831.08 |
| slack | 9.65 | 18.89 | 5255.26 | 3005.60 | 24631.36 | 8355.95 | 8355.95 | 8355.95 |
| static_single | 9.47 | 13.74 | 5264.52 | 2293.95 | 22023.63 | 7656.84 | 7656.84 | 7656.84 |
| stream_bytes | 0.88 | 3.49 | 7699.33 | 2000.87 | 20546.97 | 9761.50 | 9761.50 | 9761.50 |
| stream | 7.21 | 3.46 | 7684.80 | 2007.49 | 20591.90 | 9783.56 | 9783.56 | 9783.56 |
| stream_top | 7.18 | 4.06 | 5260.32 | 2062.85 | 21809.07 | 7557.76 | 7557.76 | 7557.76 |

Paired warm ratios and wins for the second method.

* cyclic / stream_top 1.174× [1.153, 1.196], 7/7 wins.
* bytes / stream_top 1.561× [1.546, 1.622], 7/7 wins.
* median / stream_top 1.140× [1.131, 1.178], 7/7 wins.
* lpt_one / stream_top 1.270× [1.260, 1.316], 7/7 wins.
* adaptive / stream_top 0.989× [0.978, 1.015], 1/7 wins.
* slack / stream_top 1.111× [1.083, 1.123], 7/7 wins.
* static_single / stream_top 1.007× [0.991, 1.043], 5/7 wins.
* stream_bytes / stream_top 1.284× [1.275, 1.319], 7/7 wins.
* stream / stream_top 1.295× [1.263, 1.318], 7/7 wins.
* median / stream 0.889× [0.860, 0.899], 0/7 wins.
* lpt_one / stream 0.986× [0.963, 1.016], 2/7 wins.
* slack / stream 0.856× [0.837, 0.863], 0/7 wins.
* stream_bytes / stream 1.000× [0.967, 1.010], 3/7 wins.

Collection times sum all file collections on the longest-running worker, included in residual.

| Method | File collections | Collection (ms) |
|:--|--:|--:|
| stream_bytes | 89 | 207.41 |
| stream | 89 | 206.10 |
| stream_top | 91 | 817.33 |

Fitted overhead was 30 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| cyclic | 3 | 89802 | 494.60 |
| bytes | 1 | 29934 | 9389.59 |
| median | 3 | 89802 | 175.34 |
| lpt_one | 1 | 29934 | 4595.23 |
| adaptive | 2 | 42805 | 397.10 |
| slack | 3 | 65406 | 141.60 |
| static_single | 3 | 55676 | 547.79 |
| stream_bytes | 1 | 29934 | 4202.38 |
| stream | 1 | 29934 | 4313.19 |
| stream_top | 3 | 55676 | 351.87 |
