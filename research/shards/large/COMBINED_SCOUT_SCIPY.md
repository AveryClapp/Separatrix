# D90 · concurrent counts on SciPy signal and matrices

4283 items per comparison. All 49 timed comparisons preserved both suites. Loading took 33.57 ms. One prior job per suite cost 4066.15 ms and three each cost 12183.69 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.74 | 31.48 | 1198.05 | 1787.26 | 8918.03 | 3002.94 | 3036.50 | 15220.20 |
| adaptive | 2.44 | 9.97 | 1228.93 | 1434.83 | 7716.68 | 2673.35 | 2706.91 | 6773.07 |
| stream_bytes | 0.51 | 1.05 | 1011.55 | 1637.05 | 7940.94 | 2659.15 | 2659.15 | 2659.15 |
| stream_bytes_top | 0.51 | 1.06 | 1169.53 | 1513.47 | 8158.20 | 2746.33 | 2746.33 | 2746.33 |
| pilot | 0.56 | 361.56 | 1064.58 | 1689.68 | 8231.87 | 2766.67 | 2766.67 | 2766.67 |
| cautious | 0.61 | 2.19 | 1003.96 | 1631.51 | 8055.47 | 2697.83 | 2697.83 | 2697.83 |
| scout | 0.62 | 2.12 | 1038.42 | 1674.27 | 7910.88 | 2660.80 | 2660.80 | 2660.80 |

Paired warm ratios and wins for the second method.

* median / scout 1.135× [1.077, 1.159], 7/7 wins.
* adaptive / scout 1.004× [0.959, 1.009], 4/7 wins.
* stream_bytes / scout 0.998× [0.950, 1.004], 3/7 wins.
* stream_bytes_top / scout 1.012× [1.004, 1.069], 7/7 wins.
* pilot / scout 1.028× [0.995, 1.092], 6/7 wins.
* cautious / scout 0.994× [0.955, 1.048], 2/7 wins.

Initial files in byte order. Poll time is the median maximum per worker, including any final wait. Early claims count ordinary files taken before seeing all counts, summed per job then median.

| File | Items |
|:--|--:|
| `signal/tests/test_spectral.py` | 133 |
| `signal/tests/test_windows.py` | 95 |
| `sparse/tests/test_coo.py` | 358 |

Total file size 780304 bytes.

| Method | Replicated ranks | Poll (ms) | Early claims |
|:--|:--|--:|--:|
| pilot | none | 359.92 | 0 |
| cautious | none | 0.16 | 1 |
| scout | none | 0.14 | 1 |

Collection times sum all file collections on the longest-running worker, included in residual.

| Method | File collections | Collection (ms) |
|:--|--:|--:|
| stream_bytes | 43 | 952.03 |
| stream_bytes_top | 45 | 935.55 |
| pilot | 43 | 963.21 |
| cautious | 43 | 914.77 |
| scout | 43 | 958.85 |

Fitted overhead was 124 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| median | 3 | 12849 | 62.82 |
| adaptive | 1 | 4283 | 154.49 |
| stream_bytes | 1 | 4283 | 23.64 |
| stream_bytes_top | 3 | 4549 | 48.17 |
| pilot | 1 | 4283 | 30.10 |
| cautious | 1 | 4283 | 17.59 |
| scout | 1 | 4283 | 23.13 |
