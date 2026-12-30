# D89 · concurrent counts on arithmetic and conversions

34671 items per comparison. All 49 timed comparisons preserved both suites. Loading took 224.89 ms. One prior job per suite cost 11790.25 ms and three each cost 35420.74 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 6.65 | 204.75 | 6190.77 | 4232.40 | 29336.84 | 10541.06 | 10765.95 | 46186.69 |
| adaptive | 10.64 | 12.11 | 5339.24 | 2728.02 | 23613.78 | 8141.20 | 8366.09 | 20156.35 |
| stream_bytes | 0.74 | 3.50 | 7947.56 | 2210.59 | 22745.14 | 10194.97 | 10194.97 | 10194.97 |
| stream_bytes_top | 0.72 | 3.81 | 8100.88 | 2350.95 | 22845.98 | 10505.77 | 10505.77 | 10505.77 |
| pilot | 0.80 | 4.53 | 7974.50 | 2197.94 | 22866.51 | 10252.71 | 10252.71 | 10252.71 |
| cautious | 0.84 | 4.97 | 7990.94 | 2187.56 | 23069.27 | 10222.07 | 10222.07 | 10222.07 |
| scout | 0.88 | 5.55 | 4961.59 | 3283.46 | 24134.76 | 8251.50 | 8251.50 | 8251.50 |

Paired warm ratios and wins for the second method.

* median / scout 1.251× [1.190, 1.299], 7/7 wins.
* adaptive / scout 0.967× [0.926, 0.999], 0/7 wins.
* stream_bytes / scout 1.203× [1.164, 1.260], 7/7 wins.
* stream_bytes_top / scout 1.242× [1.196, 1.281], 7/7 wins.
* pilot / scout 1.210× [1.144, 1.262], 7/7 wins.
* cautious / scout 1.210× [1.156, 1.239], 7/7 wins.

Initial files in byte order. Poll time is the median maximum per worker, including any final wait. Early claims count ordinary files taken before seeing all counts, summed per job then median.

| File | Items |
|:--|--:|
| `tests/tools/test_to_datetime.py` | 978 |
| `tests/arithmetic/test_datetime64.py` | 12871 |
| `tests/arithmetic/test_timedelta64.py` | 1733 |

Total file size 1268515 bytes.

| Method | Replicated ranks | Poll (ms) | Early claims |
|:--|:--|--:|--:|
| pilot | none | 0.23 | 0 |
| cautious | none | 0.13 | 0 |
| scout | 2 | 0.13 | 0 |

Collection times sum all file collections on the longest-running worker, included in residual.

| Method | File collections | Collection (ms) |
|:--|--:|--:|
| stream_bytes | 70 | 213.03 |
| stream_bytes_top | 72 | 300.76 |
| pilot | 70 | 218.06 |
| cautious | 70 | 214.16 |
| scout | 72 | 990.66 |

Fitted overhead was 37 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| median | 3 | 104013 | 1093.27 |
| adaptive | 2 | 47542 | 440.70 |
| stream_bytes | 1 | 34671 | 3856.53 |
| stream_bytes_top | 3 | 36627 | 4642.02 |
| pilot | 1 | 34671 | 3784.34 |
| cautious | 1 | 34671 | 3743.54 |
| scout | 3 | 60413 | 456.53 |
