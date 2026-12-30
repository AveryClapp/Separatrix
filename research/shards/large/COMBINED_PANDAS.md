# D69 · pandas process reuse

15853 items per comparison. All 63 timed comparisons preserved both suites. Loading took 103.98 ms. One prior job per suite cost 6190.15 ms and three each cost 18548.52 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| split_cyclic | 0.02 | 9.42 | 2999.86 | 2607.75 | 16666.82 | 5631.83 | 5631.83 | 5631.83 |
| split_median | 2.98 | 92.44 | 3054.94 | 2675.55 | 17224.35 | 5816.19 | 5920.17 | 24468.69 |
| split_lpt_one | 4.98 | 13.55 | 3486.32 | 1444.82 | 14444.59 | 4973.49 | 5077.47 | 11267.61 |
| cyclic | 0.01 | 6.10 | 3072.60 | 2414.01 | 16386.48 | 5524.40 | 5524.40 | 5524.40 |
| median | 2.78 | 93.71 | 3066.97 | 2309.74 | 15977.03 | 5390.08 | 5494.06 | 24042.58 |
| lpt_one | 4.80 | 7.81 | 3437.05 | 1086.54 | 13355.13 | 4552.21 | 4656.18 | 10846.33 |
| lpt | 4.28 | 7.83 | 3602.10 | 1285.13 | 14473.01 | 4908.48 | 5012.46 | 23560.98 |
| fixed | 4.73 | 7.83 | 3391.39 | 1176.07 | 13378.29 | 4571.30 | 4675.27 | 10865.42 |
| refine | 221.93 | 17.02 | 2721.54 | 1968.92 | 13796.48 | 4871.38 | 4975.36 | 11165.51 |

Paired warm ratios and wins for the second method.

* split_lpt_one / fixed 1.082× [0.717, 1.549], 6/7 wins.
* split_lpt_one / lpt_one 1.080× [0.868, 1.504], 6/7 wins.
* split_cyclic / cyclic 1.015× [0.812, 1.067], 4/7 wins.
* split_median / median 1.040× [0.675, 1.974], 4/7 wins.
* fixed / lpt_one 1.004× [0.971, 1.211], 4/7 wins.
* cyclic / refine 1.131× [0.767, 1.610], 6/7 wins.
* median / refine 1.117× [1.057, 1.247], 7/7 wins.
* lpt_one / refine 0.927× [0.795, 0.943], 0/7 wins.
* lpt / refine 0.977× [0.877, 1.494], 3/7 wins.
* fixed / refine 0.944× [0.838, 0.980], 0/7 wins.
