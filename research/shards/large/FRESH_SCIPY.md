# D93 · SciPy integration and interpolation

12 files, 1531 target cases including 27 skips or expected failures. 383 added IDs and 171 removed. All 56 jobs preserved target verdicts.

Three prior jobs cost 8906.38 ms. Loading and reconstruction took 1.25 ms. Source and target serial controls took 11797.59 and 4331.55 ms.

Medians in ms. Plan and process sum workers. Phases and residual use the longest worker. Spread is the difference between maximum and minimum process times.

| Method | Prepare | Plan | Phases | Residual | Process | Warm | First use | Scratch | Spread |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 3.68 | 1550.59 | 1435.20 | 8131.79 | 2997.79 | 2997.79 | 2997.79 | 565.68 |
| bytes | 0.34 | 4.88 | 1704.12 | 1203.73 | 6427.24 | 2911.81 | 2911.81 | 2911.81 | 1477.73 |
| median | 0.39 | 12.06 | 1512.15 | 1380.51 | 8312.07 | 2901.01 | 2902.26 | 11808.64 | 209.09 |
| lpt | 0.40 | 5.46 | 1263.80 | 1191.28 | 6636.38 | 2461.17 | 2462.42 | 11368.80 | 600.68 |
| stream_bytes | 0.30 | 0.34 | 1721.84 | 916.32 | 7163.78 | 2599.04 | 2599.04 | 2599.04 | 307.21 |
| stream_bytes_top | 0.30 | 0.36 | 1867.59 | 898.63 | 7388.78 | 2775.04 | 2775.04 | 2775.04 | 458.91 |
| pilot | 0.35 | 1.16 | 1764.19 | 918.56 | 7379.87 | 2670.85 | 2670.85 | 2670.85 | 304.55 |
| scout | 0.43 | 1.51 | 1665.60 | 913.95 | 7144.95 | 2585.74 | 2585.74 | 2585.74 | 303.50 |

Paired warm ratios and wins for scout.

* cyclic / scout 1.121× [1.020, 1.207], 7/7 wins.
* bytes / scout 1.122× [1.031, 1.181], 7/7 wins.
* median / scout 1.082× [1.060, 1.132], 7/7 wins.
* lpt / scout 0.956× [0.875, 0.996], 0/7 wins.
* stream_bytes / scout 1.009× [0.923, 1.035], 5/7 wins.
* stream_bytes_top / scout 1.051× [0.999, 1.075], 6/7 wins.
* pilot / scout 1.009× [0.961, 1.045], 6/7 wins.

Collection on longest worker, included in residual.

* stream_bytes 438.14 ms.
* stream_bytes_top 419.06 ms.
* pilot 434.79 ms.
* scout 434.75 ms.

Initial counts were [521, 137, 227] across a manifest of 480741 bytes.
