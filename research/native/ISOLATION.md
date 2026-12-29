# D10 · separate object directories for each configuration

## Paired sequence ratios

Values above 1 favor the overlay. Brackets show the range of five paired ratios.

| Project | Overlay backend | Matched baseline / overlay | Fastest baseline / overlay |
|:--|:--|--:|--:|
| zlib | ninja | 1.039 [1.019, 1.088] | ninja 1.039 [1.019, 1.088] |
| zlib | ccache | 1.016 [1.004, 1.079] | ninja 0.864 [0.793, 0.912] |
| lz4 | ninja | 1.040 [0.938, 1.043] | ninja 1.040 [0.938, 1.043] |
| lz4 | ccache | 1.021 [0.990, 1.060] | ninja 0.975 [0.952, 1.017] |
| lua | ninja | 1.017 [1.000, 1.027] | ninja 1.017 [1.000, 1.027] |
| lua | ccache | 1.005 [0.984, 1.014] | ninja 0.798 [0.782, 0.810] |

## Median milliseconds and retained KiB

The two rightmost columns report logical bytes divided by 1,024.

| Project | Method | Sequence | cold | unchanged | edit | revert | size | restore | new | repeat | Files | Artifacts |
|:--|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| zlib | ninja | 1167.76 | 319.46 | 54.76 | 120.71 | 124.07 | 301.85 | 55.42 | 121.19 | 57.60 | 2838.54 | 0.00 |
| zlib | ccache | 1377.03 | 422.90 | 59.79 | 138.75 | 85.27 | 405.73 | 50.74 | 156.29 | 57.68 | 8942.17 | 0.00 |
| zlib | overlay | 1350.30 | 436.55 | 55.07 | 138.83 | 51.64 | 411.38 | 53.58 | 148.58 | 54.24 | 8941.87 | 474.02 |
| zlib | plain_overlay | 1108.54 | 330.44 | 56.35 | 119.26 | 52.41 | 305.84 | 54.26 | 119.09 | 56.89 | 2838.41 | 474.02 |
| lz4 | ninja | 1726.27 | 653.28 | 54.25 | 100.87 | 112.51 | 578.43 | 55.26 | 104.37 | 58.04 | 1919.04 | 0.00 |
| lz4 | ccache | 1794.36 | 667.77 | 53.63 | 130.24 | 90.53 | 586.68 | 57.39 | 125.43 | 60.82 | 7911.42 | 0.00 |
| lz4 | overlay | 1737.12 | 694.97 | 56.33 | 121.64 | 54.00 | 588.52 | 52.62 | 121.21 | 57.44 | 7911.12 | 684.19 |
| lz4 | plain_overlay | 1682.98 | 637.25 | 52.46 | 100.88 | 54.41 | 579.66 | 53.73 | 109.18 | 55.38 | 1918.90 | 684.19 |
| lua | ninja | 1716.88 | 619.11 | 60.67 | 125.37 | 125.77 | 538.00 | 60.48 | 123.91 | 60.07 | 3503.63 | 0.00 |
| lua | ccache | 2143.69 | 841.11 | 60.57 | 140.37 | 90.78 | 751.91 | 58.67 | 142.69 | 60.57 | 9905.38 | 0.00 |
| lua | overlay | 2151.03 | 845.10 | 62.58 | 143.75 | 60.37 | 750.12 | 60.89 | 154.46 | 58.44 | 9904.91 | 1115.95 |
| lua | plain_overlay | 1696.40 | 626.27 | 61.65 | 139.59 | 59.91 | 543.60 | 58.06 | 131.57 | 62.44 | 3503.49 | 1115.95 |
