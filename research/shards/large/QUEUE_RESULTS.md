# D48 · SciPy queue replay

2045 target items including 17 skips or expected failures. 1872 exact matches.

Three source jobs took 15058.97 ms. Loading and reconstruction took 1.45 ms. Serial references took 7911.57 and 11016.07 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 6135 | 0.00 | 0.01 | 5.35 | 4836.21 | 1114.18 | 5954.36 | 5954.36 | 5954.36 |
| bytes | 2045 | 0.24 | 0.43 | 7.65 | 6773.04 | 790.49 | 7573.77 | 7573.77 | 7573.77 |
| median | 6135 | 0.00 | 0.47 | 16.63 | 5167.60 | 1124.81 | 6290.00 | 6291.45 | 21350.41 |
| lpt | 2045 | 0.36 | 0.55 | 6.91 | 5150.22 | 1069.47 | 6228.30 | 6229.75 | 21288.71 |
| protocol_beam | 3253 | 4.48 | 5.15 | 14.22 | 5556.28 | 923.94 | 6493.12 | 6494.57 | 21553.54 |
| selective | 3271 | 1.78 | 1.97 | 7.74 | 5937.92 | 1017.80 | 6963.68 | 6965.13 | 22024.10 |
| joint_one | 3025 | 0.75 | 1.19 | 7.60 | 5233.24 | 826.26 | 6066.02 | 6067.47 | 11105.25 |
| fifo | 6135 | 0.00 | 0.11 | 5.75 | 4758.17 | 1104.15 | 5854.54 | 5854.54 | 5854.54 |
| duration | 6135 | 0.00 | 0.43 | 8.79 | 5102.84 | 1088.15 | 6203.23 | 6204.68 | 11242.45 |
| novelty | 6135 | 0.00 | 0.42 | 8.60 | 4299.65 | 1152.13 | 5438.40 | 5439.85 | 10477.62 |

Paired warm ratios, ranges and wins for novelty.

* cyclic / novelty 1.103× [1.075, 1.135], 7/7 wins.
* bytes / novelty 1.396× [1.368, 1.436], 7/7 wins.
* median / novelty 1.163× [1.132, 1.195], 7/7 wins.
* lpt / novelty 1.148× [1.104, 1.170], 7/7 wins.
* protocol_beam / novelty 1.208× [1.169, 1.228], 7/7 wins.
* selective / novelty 1.287× [1.261, 1.318], 7/7 wins.
* joint_one / novelty 1.124× [1.109, 1.138], 7/7 wins.
* fifo / novelty 1.083× [1.049, 1.124], 7/7 wins.
* duration / novelty 1.147× [1.123, 1.174], 7/7 wins.

Joint_one, duration and novelty each charge 5037.77 ms of calibration from scratch. FIFO needs no history.

Paired warm ratios, ranges and queue wins.

* median / fifo 1.079× [1.027, 1.104], 7/7 wins.
* protocol_beam / fifo 1.110× [1.074, 1.147], 7/7 wins.
* median / duration 1.008× [0.988, 1.047], 5/7 wins.
* protocol_beam / duration 1.041× [1.033, 1.079], 7/7 wins.
* median / novelty 1.163× [1.132, 1.195], 7/7 wins.
* protocol_beam / novelty 1.208× [1.169, 1.228], 7/7 wins.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 1250.21 | 1278.13 | 15647.68 |
| bytes | 5598.11 | 5557.98 | 13448.32 |
| median | 1651.95 | 1706.41 | 15753.94 |
| lpt | 3007.35 | 3396.46 | 13857.69 |
| protocol_beam | 2607.13 | 2637.88 | 14609.29 |
| selective | 3075.35 | 3270.97 | 14382.38 |
| joint_one | 2151.35 | 2232.56 | 14444.31 |
| fifo | 835.85 | 844.60 | 15919.45 |
| duration | 1320.24 | 1268.88 | 16053.65 |
| novelty | 57.57 | 6.64 | 16295.69 |

173 unmatched IDs. Median claim time sums lock, log and unlock across all workers and is included in wall. Last column is median largest worker share of unmatched phase time.

| Queue | Batches | Claim sum (ms) | Peak share |
|:--|--:|--:|--:|
| fifo | 256 | 2.65 | 55.9% |
| duration | 449 | 3.72 | 61.5% |
| novelty | 446 | 3.67 | 60.3% |
