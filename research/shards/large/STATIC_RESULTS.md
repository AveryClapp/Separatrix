# D29 · static versus learned routing on the D28 panel

Medians in ms. Rebuilding history cost 11.06 ms. The prior jobs took 4682.81 ms together.

| Policy | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 3.33 | 748.13 | 807.15 | 1567.23 | 1567.23 | 1567.23 |
| static | 0.41 | 5.54 | 636.23 | 800.02 | 1444.88 | 1444.88 | 1444.88 |
| routed | 2.95 | 20.66 | 635.53 | 790.09 | 1448.22 | 1459.27 | 6142.08 |

Paired warm ratios, ranges and wins for the denominator.

* static / routed 0.998× [0.991, 1.015], 3/7 wins.
* cyclic / static 1.084× [1.064, 1.098], 7/7 wins.
* cyclic / routed 1.081× [1.074, 1.089], 7/7 wins.
