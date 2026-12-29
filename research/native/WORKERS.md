# D16 · json-c under serial and parallel CTest

Time ratios above 1 favor the right-hand method. Ranges span seven paired blocks.

| Window | Comparison | Ratio | Range | Wins |
|:--|:--|--:|--:|--:|
| Sequence | original-4 / size-4 | 1.034 | 0.971–1.050 | 6/7 |
| Sequence | original-1 / size-1 | 1.034 | 0.965–1.051 | 6/7 |
| Sequence | original-1 / original-4 | 1.661 | 1.515–1.709 | 7/7 |
| Sequence | size-1 / size-4 | 1.635 | 1.587–1.725 | 7/7 |
| Cold | original-4 / size-4 | 1.038 | 0.887–1.083 | 6/7 |
| Cold | original-1 / size-1 | 1.058 | 0.947–1.095 | 5/7 |
| Cold | original-1 / original-4 | 1.586 | 1.433–1.669 | 7/7 |
| Cold | size-1 / size-4 | 1.557 | 1.311–1.614 | 7/7 |
| Warm | original-4 / size-4 | 1.027 | 1.000–1.054 | 7/7 |
| Warm | original-1 / size-1 | 1.022 | 0.974–1.047 | 5/7 |
| Warm | original-1 / original-4 | 1.671 | 1.558–1.775 | 7/7 |
| Warm | size-1 / size-4 | 1.689 | 1.633–1.784 | 7/7 |

## Stage medians in ms

The suffix is the CTest worker count. Ninja always uses four workers.

| Method | Graph rewrite | Builds | Tests | Sequence |
|:--|--:|--:|--:|--:|
| original-1 | 0.00 | 610.63 | 1190.34 | 1799.78 |
| size-1 | 0.47 | 587.37 | 1173.78 | 1761.61 |
| original-4 | 0.00 | 598.76 | 492.67 | 1096.90 |
| size-4 | 0.50 | 579.02 | 486.25 | 1075.61 |
