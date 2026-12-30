# D57 · pandas conversions and strings

11366 target items including 1090 skips or expected failures. 11196 exact matches.

Three source jobs took 6309.95 ms. Loading and reconstruction took 8.41 ms. Serial references took 4325.75 and 4456.27 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 34098 | 0.00 | 0.01 | 7.61 | 885.19 | 1668.45 | 2577.03 | 2577.03 | 2577.03 |
| bytes | 11366 | 0.29 | 1.18 | 10.28 | 796.32 | 1387.74 | 2202.75 | 2202.75 | 2202.75 |
| median | 34098 | 0.00 | 2.00 | 62.91 | 870.75 | 1641.23 | 2542.55 | 2550.95 | 8860.91 |
| lpt | 11366 | 1.70 | 2.59 | 10.24 | 1012.45 | 962.58 | 1997.42 | 2005.83 | 8315.78 |
| protocol_beam | 12488 | 8.75 | 11.73 | 40.82 | 1026.98 | 1010.80 | 2066.37 | 2074.78 | 8384.73 |
| selective | 11366 | 7.45 | 8.48 | 10.50 | 1011.61 | 956.31 | 1998.30 | 2006.71 | 8316.66 |
| compressed | 11366 | 2.89 | 3.80 | 10.29 | 1098.73 | 1060.17 | 2222.61 | 2222.61 | 2222.61 |
| blend | 11366 | 3.31 | 4.20 | 10.23 | 1058.32 | 1616.55 | 2698.49 | 2698.49 | 2698.49 |
| fifo | 34098 | 0.00 | 0.10 | 9.25 | 945.36 | 1683.69 | 2670.30 | 2670.30 | 2670.30 |
| reserve_one | 15504 | 2.42 | 4.92 | 18.07 | 760.15 | 1299.22 | 2089.53 | 2097.94 | 4215.47 |
| single | 13322 | 3.33 | 4.28 | 9.31 | 818.88 | 1360.89 | 2204.08 | 2204.08 | 2204.08 |
| slack | 13322 | 3.33 | 4.27 | 9.01 | 823.58 | 1344.88 | 2184.78 | 2184.78 | 2184.78 |
| priced | 13322 | 3.37 | 4.30 | 9.64 | 824.32 | 1347.13 | 2186.90 | 2186.90 | 2186.90 |

Paired warm ratios, ranges and wins for priced.

* cyclic / priced 1.166× [1.154, 1.265], 7/7 wins.
* bytes / priced 1.005× [0.999, 1.015], 6/7 wins.
* median / priced 1.162× [1.141, 1.167], 7/7 wins.
* lpt / priced 0.904× [0.892, 0.915], 0/7 wins.
* protocol_beam / priced 0.942× [0.929, 0.947], 0/7 wins.
* selective / priced 0.906× [0.899, 0.914], 0/7 wins.
* compressed / priced 1.008× [0.994, 1.029], 6/7 wins.
* blend / priced 1.230× [1.217, 1.239], 7/7 wins.
* fifo / priced 1.207× [1.205, 1.226], 7/7 wins.
* reserve_one / priced 0.953× [0.939, 0.962], 0/7 wins.
* single / priced 0.996× [0.987, 1.019], 1/7 wins.
* slack / priced 0.999× [0.982, 1.014], 3/7 wins.

Reserve_one charges 2117.53 ms of calibration from scratch. Single and slack require no prior timings.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 52.95 | 11.09 | 7649.96 |
| bytes | 72.65 | 706.60 | 5535.28 |
| median | 18.92 | 25.70 | 7505.95 |
| lpt | 365.24 | 143.54 | 5693.19 |
| protocol_beam | 385.81 | 91.53 | 5984.67 |
| selective | 369.22 | 83.28 | 5778.97 |
| compressed | 744.24 | 1003.51 | 5617.08 |
| blend | 728.52 | 1587.51 | 5384.66 |
| fifo | 51.10 | 10.46 | 7951.21 |
| reserve_one | 269.68 | 58.80 | 6147.84 |
| single | 226.89 | 320.11 | 5986.92 |
| slack | 230.73 | 319.31 | 5938.79 |
| priced | 226.36 | 317.81 | 5916.00 |

Largest predicted private share across all workers and proxies. Measured share uses the median largest private worker phase sum divided by all phase time within each job. Claims sum worker lock times.

| Method | Shared files | Batches | Claims (ms) | Predicted | Measured |
|:--|:--|--:|--:|--:|--:|
| single | tests/tools/test_to_datetime.py | 123 | 1.32 | 27.82% | 32.55% |
| slack | tests/tools/test_to_datetime.py | 123 | 1.29 | 27.82% | 32.88% |
| priced | tests/tools/test_to_datetime.py | 123 | 1.29 | 27.82% | 32.64% |
| reserve_one | tests/strings/test_api.py | 270 | 2.06 | 43.73% | 34.53% |
