# D96 · pandas indexes

12447 source cases and 12447 target cases. All 17 source and 42 target parallel jobs matched their serial references.

One byte profile took 2149.74 ms and three took 6428.35 ms. First recorded scout took 2026.65 ms. Paired extra time for recording was 15.88 ms [-1.08, 38.22].

The summary used 4701 bytes. Loading it took 0.052 ms. Fixed and learned differed on 6 files.

Medians in ms. Plan and process sum workers. Phase and residual use the longest worker. Spread is maximum minus minimum worker process time. Scratch charges prior jobs and profile I/O.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch | Spread |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 2.07 | 66.93 | 910.89 | 1628.12 | 7654.77 | 2572.65 | 2574.29 | 9004.78 | 21.69 |
| lpt | 3.04 | 7.03 | 966.00 | 955.04 | 5845.80 | 1979.88 | 1981.52 | 8412.02 | 26.94 |
| adaptive | 6.04 | 7.14 | 988.65 | 976.46 | 5813.19 | 1989.61 | 1991.56 | 4143.50 | 51.79 |
| scout | 0.75 | 3.04 | 840.58 | 1258.65 | 6251.49 | 2117.89 | 2117.89 | 2117.89 | 29.78 |
| fixed | 2.76 | 6.99 | 849.82 | 1121.76 | 5877.09 | 1983.70 | 1983.75 | 4010.41 | 20.60 |
| learned | 3.85 | 7.23 | 757.47 | 1227.52 | 5894.89 | 1999.27 | 1999.32 | 4025.97 | 30.14 |

Paired warm ratios and wins for learned.

* median / learned 1.293× [1.273, 1.317], 7/7 wins.
* lpt / learned 0.988× [0.982, 0.995], 0/7 wins.
* adaptive / learned 0.992× [0.982, 1.001], 1/7 wins.
* scout / learned 1.056× [1.041, 1.065], 7/7 wins.
* fixed / learned 0.995× [0.984, 1.009], 2/7 wins.
