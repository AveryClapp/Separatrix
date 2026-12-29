# D20 · does exact placement help?

Separate serial calibration cost 7444.5 ms across 15 processes.

Longest calibrated item with its suite setup costs 560.22 ms (377.44 ms plus 182.78 ms).

Critical item `tests/test_more.py::TestConcurrentTee::test_concurrent_consumers`.

| Method | Predicted ms | Critical item ms | Planning ms | Wall ms |
|:--|--:|--:|--:|--:|
| balanced | 935.313 | 458.656 | 9.529 | 1040.167 |
| hybrid | 974.903 | 384.083 | 0.392 | 974.007 |
| individual | 947.809 | 387.749 | 0.512 | 965.381 |

Median paired hybrid / balanced 0.961× [0.775, 1.042]. Balanced won 2/7 blocks.

Median paired individual / balanced 0.934× [0.740, 1.023]. Balanced won 1/7 blocks.
