# D43R · pandas indexing and reshaping

6634 target items including 76 skips or expected failures. 6522 exact matches.

Three source jobs took 8321.27 ms. Loading and reconstruction took 4.79 ms. Serial references took 5140.62 and 5610.38 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 19902 | 0.00 | 0.01 | 3.65 | 1972.76 | 1207.14 | 3192.64 | 3192.64 | 3192.64 |
| bytes | 6634 | 0.41 | 0.97 | 5.09 | 1955.19 | 845.36 | 2804.98 | 2804.98 | 2804.98 |
| median | 19902 | 0.00 | 1.22 | 36.55 | 1548.92 | 1306.35 | 2872.35 | 2877.15 | 11198.42 |
| lpt | 6634 | 1.13 | 1.70 | 5.16 | 1564.31 | 855.65 | 2428.99 | 2433.78 | 10755.06 |
| protocol_beam | 9348 | 13.87 | 15.64 | 28.47 | 1905.87 | 858.11 | 2793.93 | 2798.72 | 11120.00 |
| selective | 6634 | 4.97 | 5.54 | 5.43 | 1572.12 | 862.52 | 2442.70 | 2447.49 | 10768.77 |
| robust | 6634 | 1.18 | 1.75 | 5.25 | 1504.71 | 895.98 | 2409.36 | 2414.15 | 10735.43 |
| compressed | 6634 | 5.44 | 6.01 | 5.26 | 1882.29 | 776.29 | 2675.09 | 2675.09 | 2675.09 |
| blend | 6634 | 6.34 | 6.91 | 5.93 | 1758.77 | 784.54 | 2558.63 | 2558.63 | 2558.63 |
| minimax | 6634 | 6.35 | 6.92 | 5.48 | 1937.37 | 873.32 | 2827.84 | 2827.84 | 2827.84 |

Paired warm ratios, ranges and wins for minimax.

* cyclic / minimax 1.114× [1.111, 1.133], 7/7 wins.
* bytes / minimax 0.986× [0.979, 1.007], 1/7 wins.
* median / minimax 1.012× [1.005, 1.029], 7/7 wins.
* lpt / minimax 0.857× [0.847, 0.865], 0/7 wins.
* protocol_beam / minimax 0.987× [0.971, 0.992], 0/7 wins.
* selective / minimax 0.859× [0.852, 0.867], 0/7 wins.
* robust / minimax 0.848× [0.839, 0.858], 0/7 wins.
* compressed / minimax 0.939× [0.927, 0.947], 0/7 wins.
* blend / minimax 0.900× [0.896, 0.908], 0/7 wins.

Exploratory largest worker shares. The phase column gives median maximum share of setup, call and teardown time combined. The last column includes process overhead.

| Method | Bytes | Compressed | Markers | Phase time | Process time |
|:--|--:|--:|--:|--:|--:|
| bytes | 33.36% | 36.53% | 40.57% | 43.09% | 40.33% |
| compressed | 38.31% | 33.39% | 36.51% | 41.92% | 38.43% |
| blend | 37.79% | 33.93% | 35.51% | 39.52% | 37.09% |
| minimax | 34.40% | 34.43% | 34.35% | 45.26% | 41.91% |
| lpt | 43.53% | 41.02% | 44.10% | 33.80% | 34.13% |
| robust | 43.52% | 41.81% | 45.73% | 34.11% | 33.80% |

Five largest median file shares of measured phase time under byte placement. These observations never enter routing.

| File | Bytes | Compressed | Markers | Phase time |
|:--|--:|--:|--:|--:|
| tests/reshape/test_pivot.py | 7.84% | 7.46% | 5.74% | 24.66% |
| tests/indexing/test_loc.py | 10.13% | 11.54% | 13.75% | 11.02% |
| tests/reshape/merge/test_merge.py | 8.88% | 8.98% | 9.06% | 10.88% |
| tests/indexing/test_indexing.py | 3.35% | 3.79% | 4.06% | 8.93% |
| tests/reshape/test_crosstab.py | 2.72% | 2.47% | 1.90% | 3.42% |

Exploratory paired warm ratios for blend.

* bytes / blend 1.095× [1.084, 1.111], 7/7 wins.
* compressed / blend 1.042× [1.034, 1.048], 7/7 wins.
* median / blend 1.125× [1.107, 1.143], 7/7 wins.
* robust / blend 0.942× [0.932, 0.949], 0/7 wins.
