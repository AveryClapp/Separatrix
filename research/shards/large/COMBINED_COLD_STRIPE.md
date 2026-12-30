# D77 · cold stripes on pandas arithmetic and time

29934 items per comparison. All 56 timed comparisons preserved both suites. Loading took 205.42 ms. One prior job per suite cost 12140.38 ms and three each cost 36580.01 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 5.85 | 5114.33 | 3264.65 | 24245.23 | 8434.54 | 8434.54 | 8434.54 |
| median | 5.92 | 173.56 | 5125.07 | 3436.15 | 25246.77 | 8693.16 | 8898.58 | 45478.59 |
| adaptive | 11.57 | 11.56 | 4362.55 | 2782.56 | 20815.94 | 7197.23 | 7402.65 | 19543.02 |
| single | 9.56 | 15.29 | 4767.37 | 2621.18 | 22026.15 | 7446.13 | 7446.13 | 7446.13 |
| slack | 9.66 | 18.18 | 5177.65 | 2964.99 | 24297.78 | 8231.12 | 8231.12 | 8231.12 |
| static_single | 9.53 | 13.89 | 5129.99 | 2184.69 | 21256.27 | 7375.93 | 7375.93 | 7375.93 |
| static_slack | 9.67 | 15.06 | 5749.13 | 2563.40 | 21542.62 | 8357.69 | 8357.69 | 8357.69 |
| minimax_stripes | 15.90 | 13.77 | 5898.34 | 2651.52 | 20540.46 | 8628.09 | 8628.09 | 8628.09 |

Paired warm ratios and wins for the second method.

* cyclic / minimax_stripes 0.980× [0.970, 0.986], 0/7 wins.
* median / minimax_stripes 1.007× [0.992, 1.010], 6/7 wins.
* adaptive / minimax_stripes 0.833× [0.830, 0.844], 0/7 wins.
* single / minimax_stripes 0.864× [0.858, 0.873], 0/7 wins.
* slack / minimax_stripes 0.952× [0.946, 0.961], 0/7 wins.
* static_single / minimax_stripes 0.854× [0.850, 0.860], 0/7 wins.
* static_slack / minimax_stripes 0.971× [0.958, 0.980], 0/7 wins.
* single / static_single 1.010× [1.004, 1.027], 7/7 wins.
* slack / static_slack 0.979× [0.972, 0.994], 0/7 wins.

Fitted overhead was 30 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| cyclic | 3 | 89802 | 588.11 |
| median | 3 | 89802 | 296.02 |
| adaptive | 2 | 42805 | 441.72 |
| single | 3 | 55676 | 104.22 |
| slack | 3 | 65406 | 122.21 |
| static_single | 3 | 55676 | 387.51 |
| static_slack | 3 | 65406 | 1985.68 |
| minimax_stripes | 3 | 59142 | 2788.41 |
