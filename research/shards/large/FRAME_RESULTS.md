# D34 · pandas DataFrame transfer

3269 target items including 131 skips or expected failures. 3269 exact matches.

Prior jobs took 2660.05, 2669.48, 2620.32 ms. Loading and reassembly took 2.39 ms. Serial references took 4720.9 and 4633.4 ms.

Medians in ms. Preparation includes routing. Planner times sum concurrent calls. Item and residual times refer to the longest process.

| Policy | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 5.90 | 1062.81 | 1902.96 | 2964.48 | 2964.48 | 2964.48 |
| bytes | 0.60 | 7.40 | 823.80 | 1805.48 | 2633.22 | 2633.22 | 2633.22 |
| median | 0.74 | 22.11 | 588.55 | 2058.45 | 2655.00 | 2657.39 | 10607.24 |
| one | 7.41 | 14.47 | 432.32 | 2000.26 | 2457.63 | 2460.02 | 5120.07 |
| point | 7.75 | 16.34 | 439.10 | 1989.16 | 2443.40 | 2445.79 | 10395.64 |
| protocol_beam | 8.78 | 18.58 | 458.10 | 1991.83 | 2467.61 | 2469.99 | 10419.85 |

Paired warm ratios, ranges and wins for the denominator.

* cyclic / protocol_beam 1.206× [1.194, 1.228], 7/7 wins.
* bytes / protocol_beam 1.067× [1.047, 1.080], 7/7 wins.
* median / protocol_beam 1.081× [1.069, 1.104], 7/7 wins.
* one / protocol_beam 0.993× [0.985, 1.011], 2/7 wins.
* point / protocol_beam 0.995× [0.974, 1.012], 1/7 wins.
* one / point 1.000× [0.994, 1.016], 5/7 wins.
* bytes / one 1.069× [1.058, 1.084], 7/7 wins.
* bytes / point 1.072× [1.068, 1.084], 7/7 wins.
