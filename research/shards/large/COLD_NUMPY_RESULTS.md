# D44R · NumPy cold placement transfer

5554 target items including 6 skips or expected failures. 5552 exact matches.

Three source jobs took 16317.35 ms. Loading and reconstruction took 4.05 ms. Serial references took 7330.47 and 7556.16 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 16662 | 0.00 | 0.01 | 3.85 | 4206.20 | 956.20 | 5168.48 | 5168.48 | 5168.48 |
| bytes | 5554 | 0.26 | 0.67 | 5.61 | 4247.16 | 596.32 | 4853.65 | 4853.65 | 4853.65 |
| median | 16662 | 0.00 | 0.97 | 29.85 | 2447.72 | 1034.94 | 3509.48 | 3513.54 | 19830.89 |
| lpt | 5554 | 0.87 | 1.28 | 5.35 | 4038.29 | 496.03 | 4537.99 | 4542.05 | 20859.40 |
| protocol_beam | 6307 | 5.97 | 7.31 | 19.59 | 3222.45 | 566.43 | 3804.58 | 3808.64 | 20125.99 |
| selective | 5995 | 3.63 | 4.04 | 5.59 | 3125.96 | 486.99 | 3622.21 | 3626.26 | 19943.61 |
| robust | 5554 | 0.89 | 1.30 | 5.19 | 3992.64 | 494.25 | 4492.72 | 4496.77 | 20814.13 |
| compressed | 5554 | 3.07 | 3.48 | 5.64 | 4150.78 | 605.16 | 4765.53 | 4765.53 | 4765.53 |
| minimax | 5554 | 3.58 | 3.99 | 5.25 | 4722.95 | 589.53 | 5321.23 | 5321.23 | 5321.23 |
| blend | 5554 | 3.54 | 3.95 | 5.04 | 4887.59 | 605.40 | 5507.22 | 5507.22 | 5507.22 |

Paired warm ratios, ranges and wins for blend.

* cyclic / blend 0.940× [0.930, 0.954], 0/7 wins.
* bytes / blend 0.877× [0.870, 0.893], 0/7 wins.
* median / blend 0.637× [0.629, 0.645], 0/7 wins.
* lpt / blend 0.821× [0.815, 0.831], 0/7 wins.
* protocol_beam / blend 0.692× [0.686, 0.705], 0/7 wins.
* selective / blend 0.652× [0.643, 0.671], 0/7 wins.
* robust / blend 0.816× [0.810, 0.825], 0/7 wins.
* compressed / blend 0.867× [0.862, 0.876], 0/7 wins.
* minimax / blend 0.967× [0.963, 0.976], 0/7 wins.

Exploratory largest worker shares. The phase column gives median maximum share of setup, call and teardown time combined. The last column includes process overhead.

| Method | Bytes | Compressed | Markers | Phase time | Process time |
|:--|--:|--:|--:|--:|--:|
| bytes | 33.38% | 33.75% | 36.53% | 63.00% | 55.84% |
| compressed | 34.39% | 33.37% | 39.41% | 61.46% | 54.64% |
| blend | 33.76% | 34.37% | 34.00% | 76.86% | 66.43% |
| minimax | 34.11% | 34.36% | 34.35% | 73.30% | 63.37% |
| lpt | 54.22% | 53.37% | 58.15% | 58.55% | 51.18% |
| robust | 54.22% | 53.37% | 58.15% | 58.32% | 51.13% |

Five largest median file shares of measured phase time under byte placement. These observations never enter routing.

| File | Bytes | Compressed | Markers | Phase time |
|:--|--:|--:|--:|--:|
| linalg/tests/test_linalg.py | 12.70% | 13.37% | 11.51% | 57.92% |
| ma/tests/test_core.py | 33.09% | 33.26% | 30.34% | 19.97% |
| linalg/tests/test_regression.py | 1.01% | 1.36% | 1.31% | 13.42% |
| fft/tests/test_pocketfft.py | 3.68% | 3.80% | 5.75% | 2.17% |
| polynomial/tests/test_classes.py | 2.79% | 2.57% | 2.96% | 1.16% |
