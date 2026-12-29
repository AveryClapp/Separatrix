# D9 · forward-only Lua builds

Paired blocks. Wall time in ms. Ratios above 1 favor the overlay.

| Window | Method | Block 1 | Block 2 | Block 3 | Block 4 | Block 5 | Median method / overlay |
|:--|:--|--:|--:|--:|--:|--:|--:|
| All | ninja | 1249.97 | 1263.93 | 1301.28 | 1280.81 | 1261.23 | 0.803 |
| All | ccache | 1552.84 | 1518.66 | 1586.01 | 1609.49 | 1539.58 | 0.993 |
| All | overlay | 1552.20 | 1526.17 | 1632.52 | 1620.53 | 1570.80 | 1.000 |
| Warm | ninja | 603.74 | 610.92 | 617.75 | 596.16 | 655.07 | 0.875 |
| Warm | ccache | 706.99 | 689.98 | 707.01 | 686.87 | 714.32 | 0.988 |
| Warm | overlay | 690.04 | 694.61 | 715.39 | 712.46 | 741.99 | 1.000 |
| Code edits | ninja | 593.45 | 601.33 | 606.68 | 584.80 | 644.61 | 0.875 |
| Code edits | ccache | 696.00 | 679.37 | 693.94 | 674.73 | 701.94 | 0.989 |
| Code edits | overlay | 678.02 | 683.45 | 701.93 | 699.93 | 731.01 | 1.000 |

## Per-commit medians in milliseconds

Tests run concurrently. Child CPU sums user and system time across processes.

| Commit | Method | Total | Scan | Build and read | Test wall | vararg | utf8 | pm | Child CPU |
|:--|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| [e84f7bf](https://github.com/lua/lua/commit/e84f7bf19852c35ad0a1e9a1654a7b99a211e17c) | ninja | 653.01 | 0.00 | 590.85 | 59.29 | 54.28 | 53.36 | 56.78 | 1875.37 |
| [e84f7bf](https://github.com/lua/lua/commit/e84f7bf19852c35ad0a1e9a1654a7b99a211e17c) | ccache | 845.84 | 0.00 | 791.00 | 62.49 | 57.04 | 56.18 | 60.38 | 2530.07 |
| [e84f7bf](https://github.com/lua/lua/commit/e84f7bf19852c35ad0a1e9a1654a7b99a211e17c) | overlay | 862.16 | 3.06 | 778.80 | 56.49 | 51.11 | 50.32 | 54.48 | 2523.15 |
| [e0efebd](https://github.com/lua/lua/commit/e0efebdbe4e4053c6fb78588c546f1dc23aa964a) | ninja | 10.46 | 0.00 | 2.56 | 7.99 | 2.54 | 3.18 | 7.79 | 9.84 |
| [e0efebd](https://github.com/lua/lua/commit/e0efebdbe4e4053c6fb78588c546f1dc23aa964a) | ccache | 12.14 | 0.00 | 3.20 | 8.56 | 2.90 | 2.76 | 7.41 | 10.66 |
| [e0efebd](https://github.com/lua/lua/commit/e0efebdbe4e4053c6fb78588c546f1dc23aa964a) | overlay | 12.02 | 2.80 | 0.00 | 9.22 | 2.89 | 3.01 | 7.43 | 9.30 |
| [d5212c1](https://github.com/lua/lua/commit/d5212c13b081ed62d8e1ae436779e79c79edf564) | ninja | 142.93 | 0.00 | 81.46 | 58.90 | 54.42 | 53.40 | 56.21 | 185.88 |
| [d5212c1](https://github.com/lua/lua/commit/d5212c13b081ed62d8e1ae436779e79c79edf564) | ccache | 164.67 | 0.00 | 101.03 | 63.13 | 57.52 | 57.32 | 61.25 | 242.87 |
| [d5212c1](https://github.com/lua/lua/commit/d5212c13b081ed62d8e1ae436779e79c79edf564) | overlay | 166.36 | 2.73 | 103.82 | 59.76 | 54.30 | 53.47 | 57.47 | 241.24 |
| [ae9a0cb](https://github.com/lua/lua/commit/ae9a0cbbb446499e759acae47664d1d136d7ba90) | ninja | 174.77 | 0.00 | 112.91 | 60.33 | 54.86 | 54.14 | 58.50 | 145.01 |
| [ae9a0cb](https://github.com/lua/lua/commit/ae9a0cbbb446499e759acae47664d1d136d7ba90) | ccache | 192.86 | 0.00 | 134.01 | 58.85 | 53.30 | 52.42 | 56.72 | 161.08 |
| [ae9a0cb](https://github.com/lua/lua/commit/ae9a0cbbb446499e759acae47664d1d136d7ba90) | overlay | 198.04 | 2.72 | 135.15 | 57.76 | 52.49 | 51.60 | 55.65 | 164.47 |
| [2db966f](https://github.com/lua/lua/commit/2db966fcbf757775c842bc66449d7e697826aa1d) | ninja | 145.75 | 0.00 | 76.91 | 62.65 | 56.99 | 56.96 | 60.62 | 108.85 |
| [2db966f](https://github.com/lua/lua/commit/2db966fcbf757775c842bc66449d7e697826aa1d) | ccache | 160.02 | 0.00 | 95.91 | 62.95 | 57.48 | 57.49 | 60.90 | 126.42 |
| [2db966f](https://github.com/lua/lua/commit/2db966fcbf757775c842bc66449d7e697826aa1d) | overlay | 163.44 | 2.74 | 96.23 | 61.18 | 55.82 | 54.95 | 59.95 | 127.13 |
| [7eb1ed2](https://github.com/lua/lua/commit/7eb1ed21b7057ab5f1b921f8271eddcf13659737) | ninja | 137.20 | 0.00 | 81.75 | 58.96 | 53.47 | 52.65 | 57.34 | 157.99 |
| [7eb1ed2](https://github.com/lua/lua/commit/7eb1ed21b7057ab5f1b921f8271eddcf13659737) | ccache | 162.57 | 0.00 | 98.63 | 57.28 | 51.51 | 50.93 | 55.30 | 191.23 |
| [7eb1ed2](https://github.com/lua/lua/commit/7eb1ed21b7057ab5f1b921f8271eddcf13659737) | overlay | 168.46 | 2.81 | 105.01 | 60.21 | 54.68 | 53.76 | 58.91 | 191.42 |
