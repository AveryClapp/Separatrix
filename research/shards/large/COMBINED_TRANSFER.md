# D78 · pandas conversions and windows

22078 items per comparison. All 70 timed comparisons preserved both suites. Loading took 139.30 ms. One prior job per suite cost 7076.90 ms and three each cost 21170.84 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 4.66 | 3382.40 | 3091.90 | 19338.51 | 6518.37 | 6518.37 | 6518.37 |
| bytes | 2.20 | 8.17 | 4743.19 | 2276.92 | 14956.22 | 7057.30 | 7057.30 | 7057.30 |
| median | 3.99 | 124.95 | 3460.46 | 3035.26 | 19457.69 | 6560.23 | 6699.53 | 27870.37 |
| lpt_one | 6.44 | 8.07 | 3919.12 | 1545.06 | 16139.56 | 5498.93 | 5638.23 | 12715.13 |
| adaptive | 6.85 | 7.57 | 3877.36 | 1600.58 | 16121.73 | 5505.01 | 5644.31 | 12721.21 |
| single | 7.82 | 6.49 | 4587.28 | 2599.92 | 15491.15 | 7225.41 | 7225.41 | 7225.41 |
| slack | 8.03 | 7.37 | 2898.37 | 3061.16 | 16391.46 | 6001.29 | 6001.29 | 6001.29 |
| static_single | 7.68 | 8.87 | 4766.72 | 2591.79 | 15148.21 | 7389.29 | 7389.29 | 7389.29 |
| static_slack | 7.70 | 8.86 | 3176.82 | 3057.00 | 16109.07 | 6270.38 | 6270.38 | 6270.38 |
| minimax_stripes | 9.67 | 10.11 | 3511.48 | 2955.56 | 16097.60 | 6536.01 | 6536.01 | 6536.01 |

Paired warm ratios and wins for the second method.

* cyclic / static_single 0.878× [0.875, 0.885], 0/7 wins.
* bytes / static_single 0.950× [0.942, 0.961], 0/7 wins.
* median / static_single 0.885× [0.874, 0.888], 0/7 wins.
* lpt_one / static_single 0.740× [0.732, 0.750], 0/7 wins.
* adaptive / static_single 0.744× [0.703, 0.745], 0/7 wins.
* single / static_single 0.974× [0.961, 0.990], 0/7 wins.
* slack / static_single 0.807× [0.797, 0.817], 0/7 wins.
* static_slack / static_single 0.847× [0.837, 0.854], 0/7 wins.
* minimax_stripes / static_single 0.885× [0.854, 0.891], 0/7 wins.
* median / adaptive 1.192× [1.174, 1.251], 7/7 wins.
* lpt_one / adaptive 1.006× [0.984, 1.042], 4/7 wins.

Fitted overhead was 29 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| cyclic | 3 | 66234 | 94.28 |
| bytes | 1 | 22078 | 4169.84 |
| median | 3 | 66234 | 100.56 |
| lpt_one | 1 | 22078 | 185.94 |
| adaptive | 1 | 22078 | 197.17 |
| single | 3 | 24034 | 3488.35 |
| slack | 3 | 25570 | 802.00 |
| static_single | 3 | 24034 | 4295.00 |
| static_slack | 3 | 25570 | 1886.09 |
| minimax_stripes | 3 | 32580 | 2103.30 |
