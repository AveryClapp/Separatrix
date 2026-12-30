# D113 · warning filters on three known pandas failures

2848 items per job. All 35 jobs reproduced the three expected failures. History loading and reconstruction took 9.43 ms. Calibration took 9831.54 ms.

Medians in ms. Preparation includes routing. Plan sums worker calls. Detection starts at job launch and ends at the first failed call report. Scratch adds loading and calibration for history methods.

| Method | Route | Prepare | Plan | Detection | Wall | Scratch detection | Scratch wall |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median | 0.00 | 0.63 | 61.34 | 1216.77 | 1593.51 | 11057.73 | 11434.48 |
| bytes | 0.26 | 0.52 | 5.46 | 967.65 | 1463.51 | 967.65 | 1463.51 |
| bytes_first | 0.26 | 0.52 | 6.15 | 815.31 | 1462.89 | 815.31 | 1462.89 |
| hint | 0.40 | 0.46 | 0.85 | 737.50 | 1427.93 | 10578.47 | 11268.89 |
| cached_hint | 0.39 | 0.45 | 0.84 | 742.55 | 1418.60 | 10583.51 | 11259.57 |

Paired warm detection ratios, ranges and candidate wins.

* median / cached_hint 1.633× [1.613, 1.654], 7/7 wins.
* bytes / cached_hint 1.305× [1.296, 1.338], 7/7 wins.
* bytes_first / cached_hint 1.098× [1.092, 1.221], 7/7 wins.
* hint / cached_hint 0.994× [0.981, 1.002], 1/7 wins.

Detection saved vs hint, 1/7 wins, -0.61% [-1.91%, 0.24%]

Wall saved vs hint, 7/7 wins, 0.49% [0.13%, 1.53%]
