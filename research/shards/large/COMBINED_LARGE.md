# D73R · worker overhead on extensions and containers

32839 items per comparison. All 56 timed comparisons preserved both suites. Loading took 219.92 ms. One prior job per suite cost 11916.14 ms and three each cost 36535.79 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 5.08 | 5332.03 | 7542.20 | 37278.53 | 12884.65 | 12884.65 | 12884.65 |
| median | 5.95 | 191.59 | 4460.81 | 7954.98 | 37169.70 | 12496.19 | 12716.12 | 49251.91 |
| lpt | 7.87 | 9.45 | 4738.19 | 6049.63 | 31923.76 | 10830.42 | 11050.35 | 47586.13 |
| lpt_one | 9.22 | 9.47 | 4549.93 | 6379.49 | 32408.53 | 10963.84 | 11183.76 | 23099.90 |
| delta | 29.55 | 35.46 | 5453.37 | 5275.07 | 32087.21 | 10823.98 | 11043.90 | 22960.04 |
| fixed50 | 7.32 | 9.23 | 5169.29 | 5842.80 | 32179.15 | 10890.99 | 11110.91 | 23027.05 |
| fitted | 6.98 | 10.48 | 4998.16 | 5867.23 | 32592.58 | 11050.07 | 11269.99 | 23186.13 |
| robust | 7.76 | 11.53 | 4974.60 | 6221.96 | 31869.73 | 10772.64 | 10992.57 | 22908.70 |

Paired warm ratios and wins for the second method.

* cyclic / robust 1.194× [1.082, 1.284], 7/7 wins.
* median / robust 1.171× [1.049, 1.196], 7/7 wins.
* lpt / robust 0.995× [0.909, 1.072], 3/7 wins.
* lpt_one / robust 1.018× [0.993, 1.150], 5/7 wins.
* delta / robust 1.017× [0.907, 1.099], 4/7 wins.
* fixed50 / robust 0.999× [0.922, 1.190], 3/7 wins.
* fitted / robust 1.022× [0.895, 1.110], 6/7 wins.

Fitted overhead was 46 µs per item. Changed files compare worker sets with lpt_one. Spread is median longest minus shortest process time.

| Method | Changed files | Spread (ms) |
|:--|--:|--:|
| lpt | 38 | 217.93 |
| lpt_one | 0 | 273.35 |
| delta | 41 | 76.98 |
| fixed50 | 6 | 223.64 |
| fitted | 29 | 276.13 |
| robust | 30 | 225.19 |
