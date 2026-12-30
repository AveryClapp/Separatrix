# D27 · reuse completed SciPy 1.16.0 jobs on 1.16.1

5127 items including 12 skips or expected failures. 5106 exact timing matches.

Prior job costs in execution order were 1550.61, 1565.34, 1563.24 ms.

Archive load 12.78 ms. Reassembly 0.55 ms. Serial verification 5197.0 ms.

Medians in ms. First use includes loading and rebuilding history for profiled jobs. From scratch adds the required historical jobs.

| Policy | Prepare | Plan sum | Items | Residual | Warm | First use | From scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 3.36 | 750.02 | 812.95 | 1568.76 | 1568.76 | 1568.76 |
| first | 0.78 | 24.32 | 683.87 | 852.05 | 1549.06 | 1562.39 | 3113.01 |
| median | 0.99 | 28.33 | 683.95 | 849.95 | 1549.86 | 1563.19 | 6242.38 |
| scenarios | 0.99 | 34.49 | 664.75 | 858.81 | 1544.02 | 1557.35 | 6236.54 |

Paired warm wall ratios, observed ranges and wins for the denominator.

* median / scenarios 1.006× [0.984, 1.050], 6/7 wins.
* cyclic / scenarios 1.013× [0.996, 1.025], 6/7 wins.
* cyclic / first 1.015× [1.005, 1.022], 7/7 wins.
* cyclic / median 1.012× [0.956, 1.023], 6/7 wins.
* first / median 0.998× [0.942, 1.008], 3/7 wins.
