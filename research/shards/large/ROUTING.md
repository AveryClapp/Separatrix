# D28 · routing SciPy ndimage files before collection

5127 target items, 12 skipped or expected failures. Worker collections totaled 7591 items with routing and 15381 without routing.

* `ndimage/tests/test_filters.py`, worker indices 0, 1
* `ndimage/tests/test_interpolation.py`, worker indices 2
* `ndimage/tests/test_morphology.py`, worker indices 2

History 4682.81 ms. Loading and reconstruction 11.47 ms. Serial verification 5198.28 ms.

Medians in milliseconds. Preparation includes routing. Planner times sum concurrent worker calls. Items and residual describe the longest worker.

| Policy | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.00 | 0.01 | 3.27 | 741.54 | 812.31 | 1562.23 | 1562.23 | 1562.23 |
| median | 0.00 | 0.97 | 28.21 | 684.85 | 856.00 | 1554.88 | 1566.35 | 6249.16 |
| routed | 1.49 | 2.83 | 20.40 | 641.29 | 790.24 | 1451.38 | 1462.85 | 6145.66 |
| robust | 1.49 | 2.82 | 21.92 | 639.49 | 791.08 | 1449.14 | 1460.62 | 6143.42 |

Paired warm ratios, observed ranges and wins for the denominator.

* median / routed 1.073× [1.056, 1.076], 7/7 wins.
* cyclic / routed 1.073× [1.062, 1.096], 7/7 wins.
* routed / robust 1.001× [0.994, 1.014], 5/7 wins.
* median / robust 1.071× [1.069, 1.087], 7/7 wins.
