# D49 · scikit-learn 1.8.0 → 1.9.0 online scheduling

3851 target items including 981 skips or expected failures. 3551 exact matches.

Three source jobs took 26512.76 ms. Loading and reconstruction took 3.28 ms. Serial references took 26197.62 and 27853.65 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 11553 | 0.00 | 0.01 | 5.00 | 8796.21 | 2035.23 | 10843.21 | 10843.21 | 10843.21 |
| bytes | 3851 | 0.28 | 0.63 | 6.57 | 7527.22 | 1544.73 | 9096.74 | 9096.74 | 9096.74 |
| median | 11553 | 0.00 | 0.86 | 25.10 | 6962.52 | 2057.60 | 9050.41 | 9053.69 | 35566.45 |
| lpt | 3851 | 0.71 | 1.07 | 7.06 | 7195.13 | 1671.19 | 8877.55 | 8880.84 | 35393.59 |
| protocol_beam | 6812 | 6.29 | 7.50 | 23.01 | 7718.25 | 1757.08 | 9565.79 | 9569.08 | 36081.83 |
| selective | 3928 | 2.98 | 3.33 | 7.25 | 7209.01 | 1694.66 | 8914.83 | 8918.12 | 35430.87 |
| joint_one | 3851 | 0.57 | 1.11 | 7.24 | 7294.96 | 1669.68 | 8973.10 | 8976.38 | 17691.98 |
| robust | 3851 | 0.73 | 1.08 | 6.78 | 7200.84 | 1649.72 | 8848.66 | 8851.94 | 35364.70 |
| pool | 3851 | 0.73 | 1.08 | 7.14 | 6839.25 | 1643.86 | 8502.80 | 8506.08 | 35018.84 |
| fifo | 11553 | 0.00 | 0.12 | 5.92 | 6848.90 | 2089.47 | 9120.27 | 9120.27 | 9120.27 |
| duration | 11553 | 0.00 | 0.78 | 12.33 | 8167.57 | 2212.37 | 10259.61 | 10262.90 | 18978.49 |
| novelty | 11553 | 0.00 | 0.77 | 12.27 | 7682.47 | 2218.20 | 9929.86 | 9933.15 | 18648.74 |

Paired warm ratios, ranges and wins for novelty.

* cyclic / novelty 1.111× [1.072, 1.180], 7/7 wins.
* bytes / novelty 0.912× [0.894, 0.938], 0/7 wins.
* median / novelty 0.917× [0.882, 0.959], 0/7 wins.
* lpt / novelty 0.912× [0.868, 0.914], 0/7 wins.
* protocol_beam / novelty 0.962× [0.950, 0.976], 0/7 wins.
* selective / novelty 0.902× [0.875, 0.911], 0/7 wins.
* joint_one / novelty 0.899× [0.886, 0.929], 0/7 wins.
* robust / novelty 0.882× [0.878, 0.913], 0/7 wins.
* pool / novelty 0.867× [0.834, 0.914], 0/7 wins.
* fifo / novelty 0.909× [0.872, 0.969], 0/7 wins.
* duration / novelty 1.039× [0.985, 1.061], 6/7 wins.

Joint_one, duration and novelty each charge 8715.59 ms of calibration from scratch. FIFO needs no history.

Paired warm ratios, ranges and queue wins.

* median / fifo 1.027× [0.931, 1.072], 4/7 wins.
* protocol_beam / fifo 1.049× [1.008, 1.096], 7/7 wins.
* median / duration 0.896× [0.850, 0.919], 0/7 wins.
* protocol_beam / duration 0.925× [0.914, 0.966], 0/7 wins.
* median / novelty 0.917× [0.882, 0.959], 0/7 wins.
* protocol_beam / novelty 0.962× [0.950, 0.976], 0/7 wins.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 3617.73 | 3586.70 | 25660.98 |
| bytes | 4674.73 | 4650.01 | 22384.10 |
| median | 527.57 | 493.51 | 26619.68 |
| lpt | 1575.81 | 1726.13 | 23943.53 |
| protocol_beam | 1776.55 | 1889.68 | 26720.05 |
| selective | 1616.42 | 1724.82 | 23605.68 |
| joint_one | 1229.29 | 1302.85 | 24869.34 |
| robust | 1538.55 | 1592.57 | 23760.41 |
| pool | 1168.99 | 1133.40 | 23902.95 |
| fifo | 174.63 | 47.49 | 26916.11 |
| duration | 30.82 | 33.63 | 30114.20 |
| novelty | 8.09 | 31.11 | 29716.96 |

300 unmatched IDs. Median claim time sums lock, log and unlock across all workers and is included in wall. Last column is median largest worker share of unmatched phase time.

| Queue | Batches | Claim sum (ms) | Peak share |
|:--|--:|--:|--:|
| fifo | 482 | 4.31 | 83.9% |
| duration | 831 | 7.04 | 34.5% |
| novelty | 827 | 6.60 | 33.4% |

219 of the 300 unmatched IDs were skips or expected failures. Exploratory median summed phase times in ms across workers, including fixture setup and teardown.

| Method | All | Unmatched | Matched |
|:--|--:|--:|--:|
| cyclic | 19540.74 | 1262.84 | 18284.06 |
| bytes | 17503.29 | 357.40 | 17148.22 |
| median | 20321.69 | 2593.88 | 17730.85 |
| lpt | 19049.11 | 312.30 | 18746.61 |
| protocol_beam | 21299.51 | 1408.23 | 19877.80 |
| selective | 18706.00 | 310.53 | 18391.35 |
| joint_one | 20023.21 | 1348.83 | 18672.95 |
| robust | 18947.83 | 317.56 | 18615.62 |
| pool | 18950.25 | 1256.11 | 17681.66 |
| fifo | 20601.93 | 365.64 | 19594.45 |
| duration | 23456.30 | 531.04 | 22925.26 |
| novelty | 23032.76 | 3989.41 | 19058.47 |

Three largest median unmatched phase sums under novelty, selected after measurement. Times in ms.

| ID | Novelty | FIFO | Pool | Hybrid |
|:--|--:|--:|--:|--:|
| `metrics/tests/test_classification.py::test_classification_metric_division_by_zero_nan_validation[scoring0]` | 1180.26 | 46.68 | 959.50 | 1090.71 |
| `metrics/tests/test_classification.py::test_classification_metric_division_by_zero_nan_validation[scoring1]` | 1171.94 | 17.01 | 16.97 | 1150.15 |
| `metrics/tests/test_classification.py::test_classification_metric_division_by_zero_nan_validation[scoring2]` | 1171.88 | 16.44 | 16.38 | 44.36 |
