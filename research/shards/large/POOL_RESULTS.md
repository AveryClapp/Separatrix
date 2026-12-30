# D40 · scikit-learn 1.7.2 → 1.8.0

3863 target items including 1041 skips or expected failures. 3153 exact matches.

Three source jobs took 26658.98 ms. Loading and reconstruction took 2.50 ms. Serial references took 14803.19 and 27214.37 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 11589 | 0.00 | 0.01 | 4.79 | 7104.80 | 1985.20 | 9065.09 | 9065.09 | 9065.09 |
| bytes | 3863 | 0.28 | 0.63 | 7.39 | 7538.83 | 1568.31 | 9116.28 | 9116.28 | 9116.28 |
| median | 11589 | 0.00 | 0.75 | 23.79 | 7351.09 | 1949.04 | 9311.68 | 9314.18 | 35973.16 |
| lpt | 3863 | 0.59 | 0.95 | 6.82 | 6124.65 | 1801.40 | 7954.19 | 7956.69 | 34615.68 |
| protocol_beam | 6969 | 6.12 | 7.24 | 21.56 | 7673.66 | 1646.59 | 9340.24 | 9342.74 | 36001.72 |
| selective | 3924 | 2.59 | 2.94 | 6.41 | 6141.67 | 1809.54 | 7948.90 | 7951.40 | 34610.38 |
| robust | 3863 | 0.61 | 0.96 | 7.95 | 6128.35 | 1481.68 | 7647.53 | 7650.04 | 34309.02 |
| apart | 3863 | 0.62 | 0.97 | 7.19 | 6741.91 | 1597.11 | 8294.37 | 8296.88 | 34955.86 |
| pool | 3863 | 0.61 | 0.96 | 6.67 | 6128.59 | 1601.38 | 7743.16 | 7745.66 | 34404.64 |

Paired warm ratios, ranges and wins for pool.

* cyclic / pool 1.195× [1.125, 1.254], 7/7 wins.
* bytes / pool 1.179× [1.097, 1.244], 7/7 wins.
* median / pool 1.219× [1.142, 1.236], 7/7 wins.
* lpt / pool 1.035× [0.979, 1.057], 5/7 wins.
* protocol_beam / pool 1.231× [1.140, 1.311], 7/7 wins.
* selective / pool 1.047× [0.980, 1.075], 5/7 wins.
* robust / pool 0.996× [0.936, 1.055], 3/7 wins.
* apart / pool 1.084× [1.035, 1.100], 7/7 wins.

Paired intervention in ms. Positive differences favor grouping. Worker sum counts concurrent process time.

| Measure | Apart | Pool | Median paired difference | Range | Pool wins |
|:--|--:|--:|--:|:--|--:|
| RFE parallel test | 1050.15 | 59.74 | 990.21 | [976.33, 1141.24] | 7/7 |
| Mutual information parallel tests | 1016.95 | 1076.54 | -59.82 | [-198.83, 6.10] | 2/7 |
| RFE worker | 7344.03 | 6711.53 | 717.11 | [-39.61, 1148.40] | 6/7 |
| Worker sum | 23832.80 | 21397.42 | 2435.38 | [1205.35, 3030.16] | 7/7 |
| Wall | 8294.37 | 7743.16 | 651.07 | [281.94, 723.05] | 7/7 |

Exploratory transfer diagnostics. 710 new IDs including 626 skips or expected failures. 41 source IDs disappeared.

Median worker sums and paired warm ratios for ungrouped robust placement.

| Control | Worker sum (ms) | Control / robust | Robust wins |
|:--|--:|--:|--:|
| cyclic | 25064.07 | 1.188× | 7/7 |
| bytes | 23486.96 | 1.168× | 7/7 |
| median | 25755.14 | 1.185× | 7/7 |
| lpt | 22847.30 | 1.015× | 6/7 |
| protocol_beam | 22967.41 | 1.215× | 7/7 |
| selective | 22561.19 | 1.026× | 7/7 |
| robust | 21862.76 | 1.000× | — |
| apart | 23832.80 | 1.083× | 7/7 |
| pool | 21397.42 | 1.004× | 4/7 |

| File | Robust | Apart | Pool |
|:--|--:|--:|--:|
| feature_selection/tests/test_base.py | 0 | 2 | 2 |
| feature_selection/tests/test_chi2.py | 0 | 1 | 1 |
| feature_selection/tests/test_feature_select.py | 1 | 1 | 1 |
| feature_selection/tests/test_from_model.py | 0 | 0 | 0 |
| feature_selection/tests/test_mutual_info.py | 1 | 1 | 0 |
| feature_selection/tests/test_rfe.py | 2 | 0 | 0 |
| feature_selection/tests/test_sequential.py | 2 | 2 | 2 |
| feature_selection/tests/test_variance_threshold.py | 2 | 0 | 0 |
| impute/tests/test_base.py | 2 | 0 | 0 |
| impute/tests/test_common.py | 1 | 0 | 0 |
| impute/tests/test_impute.py | 0 | 1 | 1 |
| impute/tests/test_knn.py | 0 | 2 | 2 |
| compose/tests/test_column_transformer.py | 0 | 1 | 1 |
| compose/tests/test_target.py | 2 | 0 | 0 |
| preprocessing/tests/test_common.py | 0 | 1 | 1 |
| preprocessing/tests/test_data.py | 1 | 2 | 2 |
| preprocessing/tests/test_discretization.py | 1 | 1 | 1 |
| preprocessing/tests/test_encoders.py | 2 | 2 | 2 |
| preprocessing/tests/test_function_transformer.py | 1 | 1 | 1 |
| preprocessing/tests/test_label.py | 1 | 2 | 2 |
| preprocessing/tests/test_polynomial.py | 0 | 0 | 0 |
| preprocessing/tests/test_target_encoder.py | 2 | 2 | 2 |
| metrics/tests/test_classification.py | 1 | 1 | 1 |
| metrics/tests/test_ranking.py | 2 | 2 | 2 |
| metrics/tests/test_regression.py | 2 | 0 | 0 |
