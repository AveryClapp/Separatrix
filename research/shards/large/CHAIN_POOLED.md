# D102 · pandas arithmetic and conversions

Seven source pairs and 21 new target jobs. All 34671 target cases preserved their reference verdicts.

Medians in ms. Target includes profile read. Total is the median of paired sums. Routes count distinct static file maps.

| Method | Source | Read | Target | Total | Routes |
|:--|--:|--:|--:|--:|--:|
| scout | 8109.17 | 0.000 | 8605.26 | 16743.52 | live |
| fixed | 8200.13 | 0.123 | 9028.72 | 17202.08 | 7 |
| learned | 8200.13 | 0.121 | 8135.89 | 16406.03 | 7 |

Paired ratios and wins for the second method. Savings are median differences.

* scout / learned target 1.019× [0.834, 1.100], 4/7 wins, 150.93 ms saved.
* scout / learned total 1.002× [0.911, 1.049], 4/7 wins, 25.16 ms saved.
* scout / fixed target 0.958× [0.835, 1.103], 3/7 wins, -377.20 ms saved.
* scout / fixed total 0.973× [0.912, 1.043], 2/7 wins, -458.56 ms saved.
* fixed / learned target 1.006× [0.998, 1.216], 5/7 wins, 56.42 ms saved.
* fixed / learned total 1.003× [0.999, 1.107], 5/7 wins, 56.42 ms saved.

Learned took 0.15% less time at the paired median across two jobs relative to scout. Panel criterion missed.
