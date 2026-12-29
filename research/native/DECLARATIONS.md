# D14 · same Ninja executor, different declaration order

Paired total ratios above one favor size ordering. Brackets span seven blocks.

| Project | Lexical / size | Wins | Shuffle / size | Wins |
|:--|--:|--:|--:|--:|
| zlib | 1.039 [0.733, 1.115] | 5/7 | 1.062 [0.697, 1.165] | 5/7 |
| lz4 | 0.992 [0.974, 1.022] | 2/7 | 0.981 [0.934, 1.070] | 2/7 |
| lua | 1.142 [1.036, 1.197] | 7/7 | 1.009 [0.977, 1.037] | 5/7 |
| yaml | 1.226 [1.200, 1.255] | 7/7 | 1.073 [0.966, 1.136] | 5/7 |
| png | 1.074 [1.044, 1.106] | 7/7 | 1.114 [1.025, 1.263] | 7/7 |

Panel rule MISS

## Median milliseconds

Total includes graph rewriting, build and test. No-op dispatch is separate.
Last column measures the start time of the largest source relative to the first compile.

| Project | Order | Total | Rewrite | Build | Test | No-op | Largest starts |
|:--|:--|--:|--:|--:|--:|--:|--:|
| zlib | lexical | 319.404 | 0.087 | 261.349 | 50.387 | 2.687 | 1.000 |
| zlib | shuffle | 312.180 | 0.092 | 263.144 | 48.421 | 2.822 | 28.000 |
| zlib | size | 310.858 | 0.158 | 246.834 | 51.794 | 2.795 | 0.000 |
| lz4 | lexical | 626.472 | 0.086 | 576.779 | 53.686 | 2.740 | 0.000 |
| lz4 | shuffle | 626.081 | 0.096 | 575.939 | 51.211 | 2.831 | 26.000 |
| lz4 | size | 631.931 | 0.117 | 578.268 | 51.966 | 2.928 | 0.000 |
| lua | lexical | 621.675 | 0.098 | 565.070 | 57.005 | 3.075 | 396.000 |
| lua | shuffle | 548.868 | 0.115 | 497.002 | 54.483 | 2.912 | 151.000 |
| lua | size | 551.015 | 0.351 | 486.597 | 52.793 | 3.024 | 0.000 |
| yaml | lexical | 385.843 | 0.085 | 330.331 | 52.585 | 3.007 | 89.000 |
| yaml | shuffle | 328.644 | 0.086 | 281.401 | 49.582 | 2.895 | 0.000 |
| yaml | size | 312.575 | 0.170 | 261.329 | 50.248 | 2.635 | 0.000 |
| png | lexical | 464.165 | 0.073 | 407.475 | 55.529 | 2.797 | 82.000 |
| png | shuffle | 468.934 | 0.075 | 416.326 | 59.104 | 2.902 | 145.000 |
| png | size | 433.680 | 0.145 | 368.443 | 58.743 | 2.867 | 0.000 |
