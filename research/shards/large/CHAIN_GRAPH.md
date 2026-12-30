# D103 · NetworkX graph algorithms

Seven source pairs and 21 new target jobs. All 2244 target cases preserved their reference verdicts.

Medians in ms. Target includes profile read. Total is the median of paired sums. Routes count distinct static file maps.

| Method | Source | Read | Target | Total | Routes |
|:--|--:|--:|--:|--:|--:|
| scout | 2507.09 | 0.000 | 2551.01 | 5056.47 | live |
| fixed | 2478.55 | 0.058 | 2626.77 | 5148.65 | 7 |
| learned | 2478.55 | 0.052 | 2789.16 | 5334.27 | 7 |

Paired ratios and wins for the second method. Savings are median differences.

* scout / learned target 0.918× [0.873, 0.943], 0/7 wins, -221.84 ms saved.
* scout / learned total 0.969× [0.941, 0.984], 0/7 wins, -166.22 ms saved.
* scout / fixed target 0.968× [0.924, 1.008], 1/7 wins, -83.47 ms saved.
* scout / fixed total 0.993× [0.959, 1.021], 2/7 wins, -35.03 ms saved.
* fixed / learned target 0.943× [0.903, 1.021], 1/7 wins, -158.05 ms saved.
* fixed / learned total 0.970× [0.949, 1.011], 1/7 wins, -158.05 ms saved.

Learned took 3.24% more time at the paired median across two jobs relative to scout. Panel criterion missed.
