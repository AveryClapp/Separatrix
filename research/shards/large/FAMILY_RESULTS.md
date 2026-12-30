# D50 · scikit-learn parameter families

3851 target items including 981 skips or expected failures. 3551 exact matches.

Three source jobs took 25522.84 ms. Loading and reconstruction took 3.02 ms. Serial references took 15317.52 and 17030.85 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 11553 | 0.00 | 0.01 | 5.18 | 9482.80 | 2022.78 | 11530.75 | 11530.75 | 11530.75 |
| bytes | 3851 | 0.29 | 0.64 | 7.61 | 7576.25 | 1547.56 | 9144.19 | 9144.19 | 9144.19 |
| median | 11553 | 0.00 | 0.85 | 26.04 | 7242.88 | 2064.86 | 9303.91 | 9306.93 | 34829.77 |
| lpt | 3851 | 0.70 | 1.05 | 6.79 | 7494.38 | 1728.45 | 9232.33 | 9235.35 | 34758.19 |
| protocol_beam | 6923 | 6.36 | 7.68 | 22.64 | 8004.76 | 1733.33 | 9764.25 | 9767.27 | 35290.10 |
| selective | 3876 | 3.00 | 3.35 | 7.15 | 7444.78 | 1696.45 | 9161.27 | 9164.29 | 34687.13 |
| pool | 3851 | 0.74 | 1.11 | 7.21 | 6838.88 | 1602.95 | 8486.33 | 8489.35 | 34012.19 |
| fifo | 11553 | 0.00 | 0.11 | 5.44 | 6745.09 | 2083.26 | 8956.28 | 8956.28 | 8956.28 |
| novelty | 11553 | 0.00 | 0.76 | 11.72 | 7993.23 | 2221.46 | 10198.69 | 10201.71 | 19017.20 |
| family | 11553 | 0.00 | 0.77 | 12.37 | 7931.92 | 2209.07 | 10154.32 | 10157.34 | 18972.83 |

Paired warm ratios, ranges and wins for family.

* cyclic / family 1.136× [1.070, 1.172], 7/7 wins.
* bytes / family 0.906× [0.886, 0.929], 0/7 wins.
* median / family 0.922× [0.885, 0.974], 0/7 wins.
* lpt / family 0.914× [0.892, 0.937], 0/7 wins.
* protocol_beam / family 0.974× [0.942, 0.990], 0/7 wins.
* selective / family 0.898× [0.889, 0.937], 0/7 wins.
* pool / family 0.846× [0.814, 0.889], 0/7 wins.
* fifo / family 0.909× [0.867, 0.943], 0/7 wins.
* novelty / family 1.014× [0.924, 1.036], 5/7 wins.

Novelty and family each charge 8815.49 ms of calibration from scratch. FIFO needs no history.

Paired warm ratios, ranges and queue wins.

* median / fifo 1.063× [0.953, 1.073], 4/7 wins.
* protocol_beam / fifo 1.088× [1.010, 1.132], 7/7 wins.
* median / novelty 0.912× [0.887, 0.957], 0/7 wins.
* protocol_beam / novelty 0.969× [0.920, 1.020], 1/7 wins.
* median / family 0.922× [0.885, 0.974], 0/7 wins.
* protocol_beam / family 0.974× [0.942, 0.990], 0/7 wins.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 4231.58 | 4161.31 | 26463.78 |
| bytes | 4664.77 | 4636.53 | 22444.50 |
| median | 1056.01 | 988.26 | 26803.84 |
| lpt | 1618.98 | 1728.25 | 24923.00 |
| protocol_beam | 1437.48 | 1487.73 | 27352.73 |
| selective | 1312.19 | 1338.14 | 25255.88 |
| pool | 1264.66 | 1049.80 | 23588.38 |
| fifo | 203.58 | 38.85 | 26797.79 |
| novelty | 18.28 | 34.54 | 30523.02 |
| family | 14.10 | 31.08 | 30412.51 |

300 unmatched IDs. Median claim time sums lock, log and unlock across all workers and is included in wall. Last column is median largest worker share of unmatched phase time.

| Queue | Batches | Claim sum (ms) | Peak share |
|:--|--:|--:|--:|
| fifo | 482 | 4.36 | 79.1% |
| novelty | 828 | 6.92 | 33.4% |
| family | 603 | 5.73 | 84.2% |

Median summed phase times in ms across workers. Positive paired savings favor family over novelty.

| Measure | Novelty | Family | Median paired savings | Range |
|:--|--:|--:|--:|:--|
| Scoring workers | 3.00 | 1.00 | 2.00 | [2.00, 2.00] |
| Scoring cases | 3529.32 | 1051.17 | 2478.10 | [2435.34, 2531.02] |
| Unmatched IDs | 3989.29 | 1365.25 | 2633.18 | [2580.12, 2664.22] |
| Matched IDs | 19922.46 | 22435.73 | -2227.62 | [-5021.66, -1630.69] |
| All IDs | 23928.23 | 23807.90 | 392.13 | [-2403.66, 1002.50] |
| Job wall | 10198.69 | 10154.32 | 138.29 | [-775.53, 362.03] |

Exploratory matched cases with the largest median increases under family. Each value is family minus novelty in ms.

| Matched ID | Median increase | Range |
|:--|--:|--:|
| `feature_selection/tests/test_rfe.py::test_results_per_cv_in_rfecv[42]` | 1064.62 | [1000.17, 1091.17] |
| `feature_selection/tests/test_rfe.py::test_rfe_with_joblib_threading_backend[42]` | 1050.59 | [-54.76, 1097.77] |
| `feature_selection/tests/test_from_model.py::test_fit_accepts_nan_inf` | 496.70 | [-605.93, 1362.70] |
| `feature_selection/tests/test_sequential.py::test_nan_support` | 480.42 | [-419.46, 1163.06] |
