# D98 · pandas arithmetic and conversions

34501 source cases and 34671 target cases. All 17 source and 42 target parallel jobs matched their serial references.

One byte profile took 12420.04 ms and three took 37427.62 ms. First recorded scout took 8270.14 ms. Paired extra time for recording was 71.96 ms [-22.31, 125.76].

The summary used 5522 bytes. Loading it took 0.059 ms. Fixed and learned differed on 10 files.

Medians in ms. Plan and process sum workers. Phase and residual use the longest worker. Spread is maximum minus minimum worker process time. Scratch charges prior jobs and profile I/O.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch | Spread |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 6.79 | 205.49 | 5701.16 | 4277.63 | 28686.17 | 10102.41 | 10107.29 | 47541.88 | 797.44 |
| lpt | 8.76 | 9.71 | 7755.21 | 1989.47 | 22473.25 | 9790.21 | 9795.09 | 47229.68 | 4312.20 |
| adaptive | 9.22 | 12.21 | 4933.60 | 3846.95 | 24750.98 | 8839.66 | 8845.88 | 21272.83 | 884.00 |
| scout | 0.84 | 5.69 | 5005.10 | 3213.74 | 24012.83 | 8231.19 | 8231.19 | 8231.19 | 277.95 |
| fixed | 5.22 | 11.87 | 5754.54 | 2303.76 | 23483.45 | 8099.65 | 8099.71 | 16369.85 | 576.73 |
| learned | 5.61 | 11.97 | 5794.38 | 2285.57 | 23641.59 | 8138.24 | 8138.29 | 16408.44 | 447.23 |

Paired warm ratios and wins for learned.

* median / learned 1.241× [1.237, 1.273], 7/7 wins.
* lpt / learned 1.206× [1.198, 1.249], 7/7 wins.
* adaptive / learned 1.087× [1.082, 1.096], 7/7 wins.
* scout / learned 1.013× [0.998, 1.086], 6/7 wins.
* fixed / learned 0.997× [0.993, 1.035], 1/7 wins.
