# D38 · scikit-learn preprocessing and metrics

2242 target items including 249 skips or expected failures. 2242 exact matches.

Three source jobs took 12885.37 ms. Loading and reconstruction took 1.74 ms. Serial references took 18388.51 and 17243.39 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 6726 | 0.00 | 0.01 | 4.74 | 3413.87 | 1634.34 | 5048.95 | 5048.95 | 5048.95 |
| bytes | 2242 | 0.21 | 0.41 | 6.59 | 2897.72 | 1427.25 | 4326.09 | 4326.09 | 4326.09 |
| median | 6726 | 0.00 | 0.61 | 16.00 | 3013.28 | 1627.66 | 4652.26 | 4654.00 | 17539.37 |
| lpt | 2242 | 0.42 | 0.64 | 6.42 | 2214.00 | 1326.22 | 3558.58 | 3560.32 | 16445.68 |
| protocol_beam | 3028 | 2.49 | 3.23 | 13.76 | 2283.08 | 1418.18 | 3711.15 | 3712.89 | 16598.25 |
| selective | 2242 | 1.63 | 1.84 | 6.06 | 2233.13 | 1326.77 | 3571.79 | 3573.53 | 16458.90 |

Paired warm ratios, ranges and wins for selective replication.

* cyclic / selective 1.424× [1.391, 1.440], 7/7 wins.
* bytes / selective 1.227× [1.188, 1.235], 7/7 wins.
* median / selective 1.313× [1.277, 1.320], 7/7 wins.
* lpt / selective 1.000× [0.977, 1.052], 4/7 wins.
* protocol_beam / selective 1.051× [1.019, 1.054], 7/7 wins.

Secondary paired ratios, ranges and wins for protocol beam.

* median / protocol beam 1.251× [1.241, 1.256], 7/7 wins.
* lpt / protocol beam 0.955× [0.944, 1.001], 1/7 wins.

| File | LPT workers | Beam workers | Selective workers |
|:--|:--|:--|:--|
| preprocessing/tests/test_common.py | 2 | 2 | 2 |
| preprocessing/tests/test_data.py | 0 | 0, 1 | 0 |
| preprocessing/tests/test_discretization.py | 2 | 0, 2 | 2 |
| preprocessing/tests/test_encoders.py | 1 | 1 | 1 |
| preprocessing/tests/test_function_transformer.py | 2 | 1 | 2 |
| preprocessing/tests/test_label.py | 2 | 0 | 2 |
| preprocessing/tests/test_polynomial.py | 2 | 1 | 2 |
| preprocessing/tests/test_target_encoder.py | 2 | 0, 2 | 2 |
| metrics/tests/test_classification.py | 1 | 2 | 1 |
| metrics/tests/test_ranking.py | 1 | 0 | 1 |
| metrics/tests/test_regression.py | 1 | 0, 1, 2 | 1 |
