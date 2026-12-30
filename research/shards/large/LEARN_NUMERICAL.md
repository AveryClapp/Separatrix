# D97 · SciPy numerical methods

1319 source cases and 1531 target cases. All 17 source and 42 target parallel jobs matched their serial references.

One byte profile took 2983.27 ms and three took 8975.55 ms. First recorded scout took 2589.19 ms. Paired extra time for recording was -114.12 ms [-187.04, 231.08].

The summary used 938 bytes. Loading it took 0.031 ms. Fixed and learned differed on 3 files.

Medians in ms. Plan and process sum workers. Phase and residual use the longest worker. Spread is maximum minus minimum worker process time. Scratch charges prior jobs and profile I/O.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch | Spread |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.37 | 18.32 | 1403.05 | 1369.33 | 8045.09 | 2783.25 | 2783.48 | 11759.36 | 169.30 |
| lpt | 0.41 | 10.79 | 1365.38 | 1188.19 | 6942.67 | 2565.88 | 2566.10 | 11541.98 | 590.80 |
| adaptive | 0.49 | 11.19 | 1274.53 | 1191.65 | 6693.51 | 2483.44 | 2483.69 | 5467.27 | 566.63 |
| scout | 0.43 | 1.58 | 1678.65 | 917.27 | 7168.41 | 2604.25 | 2604.25 | 2604.25 | 303.12 |
| fixed | 0.27 | 10.92 | 1416.61 | 1224.07 | 7275.81 | 2648.90 | 2648.93 | 5238.12 | 519.18 |
| learned | 0.30 | 11.09 | 1321.16 | 1217.26 | 7188.47 | 2561.00 | 2561.03 | 5150.23 | 376.49 |

Paired warm ratios and wins for learned.

* median / learned 1.114× [1.038, 1.211], 7/7 wins.
* lpt / learned 1.002× [0.911, 1.093], 4/7 wins.
* adaptive / learned 0.998× [0.940, 1.019], 3/7 wins.
* scout / learned 1.033× [0.987, 1.082], 5/7 wins.
* fixed / learned 1.043× [0.962, 1.089], 5/7 wins.
