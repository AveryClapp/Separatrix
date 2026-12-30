# D100 · pandas indexes

Seven source pairs and 21 new target jobs. All 12447 target cases preserved their reference verdicts.

Medians in ms. Target includes profile read. Total is the median of paired sums. Routes count distinct static file maps.

| Method | Source | Read | Target | Total | Routes |
|:--|--:|--:|--:|--:|--:|
| scout | 2004.30 | 0.000 | 2145.80 | 4156.76 | live |
| fixed | 2026.65 | 0.105 | 2043.90 | 4047.12 | 7 |
| learned | 2026.65 | 0.088 | 2041.60 | 4048.43 | 7 |

Paired ratios and wins for the second method. Savings are median differences.

* scout / learned target 1.056× [1.027, 1.072], 7/7 wins, 110.32 ms saved.
* scout / learned total 1.025× [1.009, 1.033], 7/7 wins, 99.09 ms saved.
* scout / fixed target 1.055× [1.032, 1.082], 7/7 wins, 114.23 ms saved.
* scout / fixed total 1.026× [1.011, 1.031], 7/7 wins, 104.41 ms saved.
* fixed / learned target 0.995× [0.987, 1.012], 2/7 wins, -9.54 ms saved.
* fixed / learned total 0.998× [0.993, 1.006], 2/7 wins, -9.54 ms saved.

Learned took 2.42% less time at the paired median across two jobs relative to scout. Panel criterion missed.
