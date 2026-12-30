# D51 · SciPy 1.16.0 → 1.17.0 parameter families

2221 target items including 17 skips or expected failures. 1868 exact matches.

Three source jobs took 22329.16 ms. Loading and reconstruction took 1.61 ms. Serial references took 11325.67 and 17846.57 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 6663 | 0.00 | 0.01 | 3.46 | 5471.27 | 1232.37 | 6714.59 | 6714.59 | 6714.59 |
| bytes | 2221 | 0.24 | 0.44 | 5.35 | 8374.17 | 936.79 | 9317.60 | 9317.60 | 9317.60 |
| median | 6663 | 0.00 | 0.48 | 17.79 | 4561.91 | 1294.03 | 5816.44 | 5818.04 | 28147.21 |
| lpt | 2221 | 0.38 | 0.58 | 5.13 | 4588.25 | 633.44 | 5215.67 | 5217.28 | 27546.44 |
| protocol_beam | 3406 | 4.40 | 5.10 | 13.67 | 4702.01 | 952.54 | 5657.41 | 5659.02 | 27988.18 |
| selective | 2221 | 1.57 | 1.78 | 4.95 | 4640.60 | 630.60 | 5275.95 | 5277.56 | 27606.72 |
| fifo | 6663 | 0.00 | 0.11 | 3.64 | 5683.36 | 1214.39 | 6926.51 | 6926.51 | 6926.51 |
| novelty | 6663 | 0.00 | 0.43 | 7.04 | 4514.98 | 1307.72 | 5815.40 | 5817.01 | 13212.78 |
| family | 6663 | 0.00 | 0.45 | 7.53 | 4551.37 | 1309.96 | 5855.82 | 5857.42 | 13253.19 |

Paired warm ratios, ranges and wins for family.

* cyclic / family 1.147× [1.112, 1.171], 7/7 wins.
* bytes / family 1.604× [1.558, 1.616], 7/7 wins.
* median / family 0.996× [0.960, 1.037], 3/7 wins.
* lpt / family 0.898× [0.880, 0.936], 0/7 wins.
* protocol_beam / family 0.969× [0.957, 0.996], 0/7 wins.
* selective / family 0.904× [0.884, 0.941], 0/7 wins.
* fifo / family 1.185× [1.170, 1.220], 7/7 wins.
* novelty / family 0.998× [0.978, 1.015], 3/7 wins.

Novelty and family each charge 7395.77 ms of calibration from scratch. FIFO needs no history.

Paired warm ratios, ranges and queue wins.

* median / fifo 0.827× [0.814, 0.857], 0/7 wins.
* protocol_beam / fifo 0.817× [0.798, 0.839], 0/7 wins.
* median / novelty 0.989× [0.953, 1.039], 3/7 wins.
* protocol_beam / novelty 0.973× [0.951, 1.019], 2/7 wins.
* median / family 0.996× [0.960, 1.037], 3/7 wins.
* protocol_beam / family 0.969× [0.957, 0.996], 0/7 wins.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 1590.28 | 1545.42 | 17105.74 |
| bytes | 7506.42 | 7457.64 | 14151.08 |
| median | 156.34 | 170.18 | 17263.98 |
| lpt | 643.63 | 226.71 | 15328.76 |
| protocol_beam | 524.09 | 508.11 | 16269.13 |
| selective | 613.34 | 208.11 | 15501.40 |
| fifo | 2071.52 | 1986.10 | 16858.87 |
| novelty | 65.83 | 7.64 | 17422.64 |
| family | 59.56 | 9.17 | 17527.31 |

353 unmatched IDs. Median claim time sums lock, log and unlock across all workers and is included in wall. Last column is median largest worker share of unmatched phase time.

| Queue | Batches | Claim sum (ms) | Peak share |
|:--|--:|--:|--:|
| fifo | 278 | 2.72 | 43.1% |
| novelty | 640 | 4.90 | 34.1% |
| family | 445 | 3.91 | 34.4% |

Median summed phase times in ms across workers. Positive paired savings favor family over novelty.

| Measure | Novelty | Family | Median paired savings | Range |
|:--|--:|--:|--:|:--|
| Unmatched IDs | 928.20 | 885.89 | 40.64 | [21.25, 379.62] |
| Matched IDs | 12547.74 | 12792.43 | -212.85 | [-382.44, 275.05] |
| All IDs | 13482.44 | 13659.98 | -6.51 | [-334.84, 314.21] |
| Job wall | 5815.40 | 5855.82 | -11.56 | [-125.36, 85.96] |

Exploratory matched cases with the largest median increases under family. Each value is family minus novelty in ms.

| Matched ID | Median increase | Range |
|:--|--:|--:|
| `spatial/tests/test_distance.py::TestPdist::test_pdist_cosine_iris_nonC` | 6.73 | [-14.05, 13.32] |
| `spatial/tests/test_kdtree.py::test_kdtree_count_neighbous_multiple_r[cKDTree]` | 6.03 | [-101.62, 68.29] |
| `spatial/tests/test_distance.py::TestPdist::test_pdist_correlation_iris` | 5.43 | [-4.70, 11.06] |
| `spatial/tests/test_distance.py::TestPdist::test_pdist_correlation_iris_float32` | 5.02 | [-18.63, 11.56] |
