# D101 · SciPy numerical methods

Seven source pairs and 21 new target jobs. All 1531 target cases preserved their reference verdicts.

Medians in ms. Target includes profile read. Total is the median of paired sums. Routes count distinct static file maps.

| Method | Source | Read | Target | Total | Routes |
|:--|--:|--:|--:|--:|--:|
| scout | 2641.79 | 0.000 | 2726.07 | 5330.60 | live |
| fixed | 2529.15 | 0.048 | 2714.52 | 5243.67 | 7 |
| learned | 2529.15 | 0.037 | 2538.25 | 5146.46 | 6 |

Paired ratios and wins for the second method. Savings are median differences.

* scout / learned target 1.068× [0.964, 1.159], 5/7 wins, 173.35 ms saved.
* scout / learned total 1.040× [1.003, 1.091], 7/7 wins, 207.12 ms saved.
* scout / fixed target 1.006× [0.956, 1.090], 5/7 wins, 16.20 ms saved.
* scout / fixed total 1.024× [0.960, 1.078], 5/7 wins, 124.89 ms saved.
* fixed / learned target 1.023× [0.916, 1.153], 5/7 wins, 58.39 ms saved.
* fixed / learned total 1.011× [0.956, 1.074], 5/7 wins, 58.39 ms saved.

Learned took 3.86% less time at the paired median across two jobs relative to scout. Panel criterion missed.
