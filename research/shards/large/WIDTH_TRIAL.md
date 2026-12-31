# D167 · selected SciPy subset

Seven scouts matched 1,012 source verdicts and 28 targets matched 1,222 verdicts. Median scout including write 1998.39 ms. Hybrid calibration including extraction and write 7348.76 ms.

Setup scenarios changed 0/7 choices. Widths in block order follow.

* single 1, 1, 1, 1, 1, 1, 1

* fixed 1, 1, 1, 1, 1, 1, 1

* elastic 1, 1, 1, 1, 1, 1, 1

Medians in ms. Plan, phase and process sum workers. Warm includes
read and publication. Pair adds the required source job. Scratch
also charges calibration to hybrid.

| Arm | Read | Publish | Plan | Phase | Process | Warm | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.19 | 0.31 | 10.30 | 3950.91 | 6947.06 | 2341.32 | 4356.41 | 11705.17 |
| single | 0.09 | 0.31 | 0.28 | 3466.92 | 5925.57 | 2057.95 | 4064.73 | 4064.73 |
| fixed | 0.04 | 0.33 | 0.28 | 3720.86 | 6185.02 | 2140.52 | 4145.06 | 4145.06 |
| elastic | 0.06 | 0.34 | 0.27 | 3548.63 | 6002.18 | 2081.93 | 4068.91 | 4068.91 |

Elastic versus median paired warm savings 12.49%, range 7.98% to 15.71%, 7/7 wins.

Elastic versus single paired warm savings 0.44%, range -5.12% to 3.06%, 4/7 wins.

Elastic versus fixed paired warm savings 4.24%, range -1.24% to 6.86%, 4/7 wins.

Exploratory fixed-setup leader share of total modeled work.
Projected removes one file from each D165 scout. Fresh measures
the smaller panel directly. The first file in the queue was
the same throughout.

| Scout | Leader | Min | Median | Max |
|:--|:--|--:|--:|--:|
| Projected | interpolate/tests/test_rgi.py | 32.56% | 34.36% | 34.44% |
| Fresh | interpolate/tests/test_rgi.py | 32.42% | 32.71% | 32.87% |

Criterion missed.
