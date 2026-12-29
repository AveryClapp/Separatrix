# D19 · can the bottleneck be split?

Separate serial calibration cost 7697.2 ms across 15 processes.

Longest calibrated item with its suite setup costs 638.70 ms (452.02 ms plus 186.68 ms).

Critical item `tests/test_more.py::TestConcurrentTee::test_concurrent_consumers`.

| Method | Predicted ms | Critical item ms | Planning ms | Wall ms |
|:--|--:|--:|--:|--:|
| count | 1342.782 | 379.010 | 0.066 | 1259.532 |
| balanced | 966.788 | 397.152 | 1.567 | 980.448 |

Median paired count / balanced 1.287× [1.274, 1.354]. Balanced won 7/7 blocks.
