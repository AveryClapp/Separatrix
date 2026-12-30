# D68 · SciPy process reuse

4283 items per comparison. All 63 timed comparisons preserved both suites. Loading took 32.77 ms. One prior job per suite cost 4066.15 ms and three each cost 12183.69 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| split_cyclic | 0.02 | 17.17 | 1373.45 | 2740.15 | 11915.54 | 4120.18 | 4120.18 | 4120.18 |
| split_median | 0.97 | 40.78 | 1326.37 | 2828.90 | 12464.72 | 4209.35 | 4242.12 | 16425.81 |
| split_lpt_one | 1.33 | 21.77 | 1080.96 | 2473.02 | 9743.52 | 3571.98 | 3604.75 | 7670.90 |
| cyclic | 0.01 | 8.17 | 1258.27 | 1781.74 | 8950.16 | 3051.56 | 3051.56 | 3051.56 |
| median | 0.76 | 29.76 | 1222.73 | 1756.11 | 8824.91 | 2994.40 | 3027.17 | 15210.86 |
| lpt_one | 1.27 | 9.73 | 1370.47 | 1386.67 | 8134.18 | 2754.93 | 2787.70 | 6853.86 |
| lpt | 1.12 | 10.26 | 1218.22 | 1426.17 | 7920.69 | 2688.63 | 2721.40 | 14905.10 |
| fixed | 1.32 | 10.62 | 1282.37 | 1373.21 | 7880.97 | 2663.45 | 2696.22 | 6762.38 |
| refine | 33.15 | 11.03 | 1182.35 | 1439.95 | 7830.92 | 2650.98 | 2683.76 | 6749.91 |

Paired warm ratios and wins for the second method.

* split_lpt_one / fixed 1.358× [1.271, 1.437], 7/7 wins.
* split_lpt_one / lpt_one 1.352× [1.219, 1.458], 7/7 wins.
* split_cyclic / cyclic 1.358× [1.301, 1.386], 7/7 wins.
* split_median / median 1.336× [1.096, 1.453], 7/7 wins.
* fixed / lpt_one 0.950× [0.931, 1.074], 3/7 wins.
* cyclic / refine 1.151× [1.057, 1.201], 7/7 wins.
* median / refine 1.153× [1.080, 1.452], 7/7 wins.
* lpt_one / refine 1.030× [0.949, 1.072], 4/7 wins.
* lpt / refine 1.002× [0.924, 1.124], 4/7 wins.
* fixed / refine 0.990× [0.932, 1.151], 3/7 wins.
