# D39 · scikit-learn feature selection, imputation and composition

952 target items including 168 skips or expected failures. 941 exact matches.

Three source jobs took 18483.37 ms. Loading and reconstruction took 0.80 ms. Serial references took 9315.83 and 9404.76 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 2856 | 0.00 | 0.01 | 4.70 | 4827.77 | 1485.50 | 6317.59 | 6317.59 | 6317.59 |
| bytes | 952 | 0.23 | 0.33 | 6.20 | 5375.25 | 1313.83 | 6690.02 | 6690.02 | 6690.02 |
| median | 2856 | 0.00 | 0.40 | 10.02 | 4722.96 | 1493.73 | 6256.36 | 6257.16 | 24740.54 |
| lpt | 952 | 0.20 | 0.30 | 5.92 | 4338.59 | 1263.82 | 5571.11 | 5571.91 | 24055.29 |
| protocol_beam | 1708 | 2.94 | 3.40 | 10.64 | 4032.10 | 1399.07 | 5439.13 | 5439.94 | 23923.31 |
| selective | 1500 | 0.97 | 1.07 | 6.48 | 4176.18 | 1325.82 | 5534.18 | 5534.99 | 24018.36 |
| single | 1507 | 0.56 | 0.66 | 6.14 | 4152.87 | 1343.56 | 5529.13 | 5529.94 | 11663.20 |
| shock | 1002 | 0.77 | 0.87 | 6.36 | 4320.32 | 1268.86 | 5571.49 | 5572.29 | 11705.55 |

Paired warm ratios, ranges and wins for shock.

* cyclic / shock 1.137× [1.099, 1.228], 7/7 wins.
* bytes / shock 1.196× [1.149, 1.300], 7/7 wins.
* median / shock 1.126× [1.088, 1.195], 7/7 wins.
* lpt / shock 1.025× [0.938, 1.082], 4/7 wins.
* protocol_beam / shock 0.996× [0.922, 1.053], 2/7 wins.
* selective / shock 0.989× [0.937, 1.120], 3/7 wins.
* single / shock 1.017× [0.927, 1.068], 4/7 wins.

Single and shock each charge 6133.26 ms of calibration from scratch.

Projected target runs to repay calibration and loading versus cyclic, assuming constant median paired savings and reuse of the loaded profile.

* median — 1981 (9.33 ms saved per run)
* lpt — 28 (682.65 ms saved per run)
* protocol_beam — 21 (891.70 ms saved per run)
* selective — 22 (843.10 ms saved per run)
* single — 8 (848.15 ms saved per run)
* shock — 9 (766.25 ms saved per run)

Projected target runs to repay calibration and loading versus bytes, assuming constant median paired savings and reuse of the loaded profile.

* median — 41 (454.99 ms saved per run)
* lpt — 18 (1049.18 ms saved per run)
* protocol_beam — 15 (1232.29 ms saved per run)
* selective — 16 (1184.08 ms saved per run)
* single — 5 (1243.60 ms saved per run)
* shock — 6 (1097.17 ms saved per run)

| File | LPT | Selective | Single | Shock |
|:--|:--|:--|:--|:--|
| feature_selection/tests/test_base.py | 2 | 2 | 2 | 2 |
| feature_selection/tests/test_chi2.py | 2 | 2 | 2 | 2 |
| feature_selection/tests/test_feature_select.py | 1 | 1 | 1 | 1 |
| feature_selection/tests/test_from_model.py | 0 | 0, 2 | 0, 2 | 0, 2 |
| feature_selection/tests/test_mutual_info.py | 2 | 2 | 2 | 2 |
| feature_selection/tests/test_rfe.py | 0 | 0 | 0 | 0 |
| feature_selection/tests/test_sequential.py | 1 | 1 | 1 | 1 |
| feature_selection/tests/test_variance_threshold.py | 2 | 2 | 2 | 2 |
| impute/tests/test_base.py | 2 | 2 | 2 | 2 |
| impute/tests/test_common.py | 2 | 0, 1 | 2 | 2 |
| impute/tests/test_impute.py | 2 | 2 | 2 | 2 |
| impute/tests/test_knn.py | 2 | 2 | 0, 1 | 2 |
| compose/tests/test_column_transformer.py | 1 | 0, 1, 2 | 0, 1, 2 | 1 |
| compose/tests/test_target.py | 2 | 2 | 2 | 2 |

Exploratory item diagnostics in ms. First source protocol ≥500 ms, exact matches only. Target columns give median setup, call and teardown combined across blocks.

| Item | Source | cyclic | bytes | median | lpt | protocol_beam | selective | single | shock |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| `feature_selection/tests/test_mutual_info.py::test_mutual_info_n_jobs[42-mutual_info_regression-make_regression]` | 1011.8 | 1065.3 | 1020.7 | 1035.2 | 1038.0 | 1056.2 | 1014.3 | 1012.2 | 1007.6 |
| `feature_selection/tests/test_rfe.py::test_rfe_cv_n_jobs[42]` | 926.0 | 54.8 | 993.4 | 1060.5 | 1078.9 | 60.2 | 1085.6 | 1077.9 | 1057.0 |
| `feature_selection/tests/test_sequential.py::test_nan_support` | 720.8 | 881.2 | 1541.3 | 978.4 | 787.7 | 648.0 | 815.1 | 808.1 | 1004.1 |
| `compose/tests/test_column_transformer.py::test_column_transformer_auto_memmap` | 930.2 | 855.5 | 897.0 | 927.2 | 916.0 | 919.5 | 941.2 | 930.8 | 914.9 |
