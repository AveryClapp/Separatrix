# D178 · scikit-learn setup signal

All 35 jobs matched 3,851 verdicts, including 300 IDs unseen in the prior release. Calibration and serialization cost 26514.45 ms.

Positive files and zero-based worker assignments.

| File | Mentions | Ungrouped | Manual | Signal |
|:--|--:|--:|--:|--:|
| feature_selection/tests/test_mutual_info.py | 4 | 0 | 0 | 0 |
| feature_selection/tests/test_rfe.py | 4 | 2 | 0 | 0 |
| compose/tests/test_column_transformer.py | 9 | 0 | 0 | 0 |
| metrics/tests/test_classification.py | 2 | 2 | 1 | 0 |

Medians in ms. Prepare includes routing. Plan, phase and process
sum the workers. New is summed phase time on unmatched IDs. Gap
is the longest minus shortest worker. Warm includes the read.

| Arm | Read | Route | Prepare | Plan | Phase | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.57 | 0.00 | 0.84 | 27.02 | 21518.62 | 2665.03 | 28186.07 | 758.72 | 9687.11 | 36201.56 |
| bytes | 0.00 | 0.29 | 0.65 | 7.43 | 18821.87 | 368.64 | 23990.48 | 4843.93 | 9694.37 | 9694.37 |
| robust | 0.56 | 0.69 | 1.04 | 7.85 | 19889.79 | 328.66 | 24915.77 | 1731.02 | 9364.58 | 35879.03 |
| pool | 0.56 | 0.70 | 1.06 | 7.19 | 20337.45 | 1316.44 | 25565.66 | 813.27 | 8954.19 | 35468.64 |
| signal | 0.57 | 1.88 | 2.23 | 7.20 | 21470.52 | 1433.92 | 26495.33 | 882.20 | 9223.06 | 35737.51 |

Signal versus median paired warm savings 6.56%, range 1.33% to 7.74%, 7/7 wins.

Signal versus bytes paired warm savings 5.49%, range 1.70% to 11.08%, 7/7 wins.

Signal versus robust paired warm savings 1.26%, range -0.16% to 5.04%, 6/7 wins.

Signal versus pool paired warm savings -3.20%, range -5.78% to 1.25%, 1/7 wins.

Criterion missed.
