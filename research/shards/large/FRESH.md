# D92 · fresh pandas index transfer

61 files, 12447 target cases including 367 skips or expected failures. 0 added IDs and 0 removed. All 56 jobs preserved target verdicts.

Three prior jobs cost 6540.75 ms. Loading and reconstruction took 9.83 ms. Source and target serial controls took 4529.67 and 4388.11 ms.

Medians in ms. Plan and process sum workers. Phases and residual use the longest worker. Spread is the difference between maximum and minimum process times.

| Method | Prepare | Plan | Phases | Residual | Process | Warm | First use | Scratch | Spread |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 9.40 | 929.55 | 1651.77 | 7681.58 | 2601.53 | 2601.53 | 2601.53 | 46.90 |
| bytes | 1.49 | 12.66 | 1142.36 | 1209.88 | 5526.94 | 2377.82 | 2377.82 | 2377.82 | 808.90 |
| median | 2.07 | 72.08 | 909.31 | 1671.69 | 7803.25 | 2621.72 | 2631.56 | 9172.31 | 18.49 |
| lpt | 3.06 | 11.58 | 837.89 | 1135.26 | 5905.12 | 1994.57 | 2004.41 | 8545.16 | 36.75 |
| stream_bytes | 0.62 | 1.84 | 803.52 | 1293.16 | 6298.22 | 2123.99 | 2123.99 | 2123.99 | 35.83 |
| stream_bytes_top | 0.63 | 1.90 | 790.59 | 1372.35 | 6446.27 | 2184.32 | 2184.32 | 2184.32 | 35.26 |
| pilot | 0.68 | 2.62 | 797.50 | 1329.05 | 6311.88 | 2139.29 | 2139.29 | 2139.29 | 26.64 |
| scout | 0.75 | 3.04 | 794.37 | 1315.43 | 6299.68 | 2134.93 | 2134.93 | 2134.93 | 38.14 |

Paired warm ratios and wins for scout.

* cyclic / scout 1.220× [1.203, 1.241], 7/7 wins.
* bytes / scout 1.110× [1.103, 1.136], 7/7 wins.
* median / scout 1.223× [1.209, 1.272], 7/7 wins.
* lpt / scout 0.939× [0.933, 0.951], 0/7 wins.
* stream_bytes / scout 0.994× [0.986, 1.005], 2/7 wins.
* stream_bytes_top / scout 1.026× [1.004, 1.042], 7/7 wins.
* pilot / scout 0.998× [0.990, 1.017], 3/7 wins.

Collection on longest worker, included in residual.

* stream_bytes 382.98 ms.
* stream_bytes_top 388.35 ms.
* pilot 321.89 ms.
* scout 321.76 ms.

Initial counts were [1571, 1164, 249] across a manifest of 563621 bytes.
