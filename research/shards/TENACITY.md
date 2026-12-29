# D21 · Tenacity transfer

142 target tests per job. Three parent profiles cost 5627.98 ms together.

Medians in ms. Cold includes calibration. Failure is the first failed call report inside pytest.

| Revision | Method | Collect | Plan | Execute and verify | Wall | Cold wall | Failure | Cold failure |
|:--|:--|--:|--:|--:|--:|--:|--:|--:|
| bad | median | 97.730 | 0.191 | 717.028 | 815.165 | 6443.147 | 231.000 | 5858.982 |
| bad | new | 97.626 | 0.198 | 715.675 | 813.499 | 6441.481 | 206.545 | 5834.527 |
| bad | envelope | 98.605 | 0.188 | 716.816 | 815.611 | 6443.593 | 208.593 | 5836.575 |
| fixed | median | 99.086 | 0.197 | 711.496 | 808.638 | 6436.620 | — | — |
| fixed | new | 99.639 | 0.200 | 728.099 | 833.391 | 6461.373 | — | — |
| fixed | envelope | 106.028 | 0.215 | 717.915 | 819.206 | 6447.188 | — | — |

Paired ratios before calibration. Wins favor the denominator. Brackets give observed ranges.

* bad wall, new / envelope 1.001× [0.989, 1.010], 4/7 wins.
* failure, median / new 1.118× [1.059, 1.138], 7/7 wins.
* fixed wall, new / envelope 1.000× [0.906, 1.047], 3/7 wins.
