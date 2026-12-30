# D91 · concurrent counts on arrays and arithmetic

28446 items per comparison. All 49 timed comparisons preserved both suites. Loading took 195.15 ms. One prior job per suite cost 10903.50 ms and three each cost 32798.42 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 5.78 | 167.17 | 4584.26 | 3445.91 | 23696.83 | 8114.11 | 8309.27 | 41107.69 |
| adaptive | 12.57 | 12.07 | 4473.94 | 2207.48 | 19751.35 | 6727.82 | 6922.97 | 17826.47 |
| stream_bytes | 0.94 | 3.40 | 7442.63 | 2099.65 | 18380.75 | 9601.06 | 9601.06 | 9601.06 |
| stream_bytes_top | 0.93 | 4.05 | 4311.58 | 2685.78 | 20756.13 | 7005.17 | 7005.17 | 7005.17 |
| pilot | 0.99 | 5.12 | 4417.13 | 2483.20 | 20574.00 | 6948.62 | 6948.62 | 6948.62 |
| cautious | 1.06 | 5.38 | 4455.24 | 2597.50 | 21193.99 | 7172.64 | 7172.64 | 7172.64 |
| scout | 1.05 | 5.43 | 4413.24 | 2625.65 | 20622.04 | 6974.93 | 6974.93 | 6974.93 |

Paired warm ratios and wins for the second method.

* median / scout 1.150× [1.121, 1.179], 7/7 wins.
* adaptive / scout 0.959× [0.927, 0.987], 0/7 wins.
* stream_bytes / scout 1.376× [1.323, 1.396], 7/7 wins.
* stream_bytes_top / scout 1.004× [0.953, 1.039], 4/7 wins.
* pilot / scout 0.996× [0.978, 0.999], 0/7 wins.
* cautious / scout 1.026× [0.943, 1.051], 4/7 wins.

Initial files in byte order. Poll time is the median maximum per worker, including any final wait. Early claims count ordinary files taken before seeing all counts, summed per job then median.

| File | Items |
|:--|--:|
| `tests/arithmetic/test_datetime64.py` | 12871 |
| `tests/arithmetic/test_timedelta64.py` | 1733 |
| `tests/arithmetic/test_period.py` | 708 |

Total file size 1102853 bytes.

| Method | Replicated ranks | Poll (ms) | Early claims |
|:--|:--|--:|--:|
| pilot | 1 | 0.23 | 0 |
| cautious | 1 | 0.13 | 0 |
| scout | 1 | 0.16 | 0 |

Collection times sum all file collections on the longest-running worker, included in residual.

| Method | File collections | Collection (ms) |
|:--|--:|--:|
| stream_bytes | 102 | 208.33 |
| stream_bytes_top | 104 | 822.29 |
| pilot | 104 | 820.37 |
| cautious | 104 | 819.82 |
| scout | 104 | 846.19 |

Fitted overhead was 19 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| median | 3 | 85338 | 317.32 |
| adaptive | 2 | 41317 | 254.46 |
| stream_bytes | 1 | 28446 | 5111.84 |
| stream_bytes_top | 3 | 54188 | 92.53 |
| pilot | 3 | 54188 | 82.23 |
| cautious | 3 | 54188 | 91.25 |
| scout | 3 | 54188 | 83.36 |
