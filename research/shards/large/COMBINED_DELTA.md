# D71 · pandas incremental planning replay

15853 items per comparison. All 21 timed comparisons preserved both suites. Loading took 106.69 ms. One prior job per suite cost 6190.15 ms and three each cost 18548.52 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| lpt_one | 4.65 | 8.15 | 3410.52 | 1068.59 | 13279.82 | 4522.57 | 4629.26 | 10819.41 |
| original | 193.62 | 17.79 | 2777.62 | 1994.80 | 14418.23 | 5115.14 | 5221.83 | 11411.98 |
| delta | 18.34 | 17.08 | 2720.89 | 1921.18 | 13798.34 | 4682.79 | 4789.48 | 10979.62 |

Paired warm ratios and wins for the second method.

* original / delta 1.075× [1.020, 1.312], 7/7 wins.
* lpt_one / delta 0.967× [0.921, 1.130], 3/7 wins.
