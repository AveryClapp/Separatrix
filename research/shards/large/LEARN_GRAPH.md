# D99 · NetworkX graph algorithms

2207 source cases and 2244 target cases. All 17 source and 42 target parallel jobs matched their serial references.

One byte profile took 2547.98 ms and three took 7689.10 ms. First recorded scout took 2389.89 ms. Paired extra time for recording was -62.21 ms [-87.50, 32.37].

The summary used 5450 bytes. Loading it took 0.053 ms. Fixed and learned differed on 49 files.

Medians in ms. Plan and process sum workers. Phase and residual use the longest worker. Spread is maximum minus minimum worker process time. Scratch charges prior jobs and profile I/O.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch | Spread |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.51 | 19.23 | 1869.96 | 1814.74 | 10369.37 | 3685.55 | 3685.90 | 11375.44 | 617.93 |
| lpt | 0.68 | 8.11 | 1546.71 | 1090.84 | 7529.97 | 2644.77 | 2645.12 | 10334.65 | 276.89 |
| adaptive | 4.24 | 8.09 | 1457.49 | 1193.18 | 7617.31 | 2661.52 | 2661.93 | 5210.41 | 260.72 |
| scout | 0.76 | 2.43 | 1002.14 | 1561.39 | 7654.79 | 2574.39 | 2574.39 | 2574.39 | 35.49 |
| fixed | 3.22 | 8.48 | 1196.35 | 1401.18 | 7291.17 | 2601.12 | 2601.18 | 4991.07 | 454.92 |
| learned | 3.88 | 8.17 | 1397.98 | 1365.23 | 7851.65 | 2768.50 | 2768.55 | 5158.45 | 230.74 |

Paired warm ratios and wins for learned.

* median / learned 1.332× [1.231, 1.367], 7/7 wins.
* lpt / learned 0.948× [0.908, 1.010], 2/7 wins.
* adaptive / learned 0.963× [0.917, 1.010], 1/7 wins.
* scout / learned 0.922× [0.858, 0.970], 0/7 wins.
* fixed / learned 0.936× [0.868, 0.941], 0/7 wins.
