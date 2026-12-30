# D75 · pandas registration affinity

32839 items per comparison. All 28 timed comparisons preserved both suites. Loading took 218.53 ms. One prior job per suite cost 11916.14 ms and three each cost 36535.79 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 5.63 | 191.21 | 4453.25 | 7835.50 | 36734.96 | 12375.17 | 12593.70 | 49129.48 |
| lpt_one | 9.37 | 9.70 | 4494.81 | 6059.59 | 31235.15 | 10563.85 | 10782.38 | 22698.51 |
| robust | 7.91 | 9.47 | 5001.52 | 5617.37 | 31578.56 | 10680.87 | 10899.40 | 22815.54 |
| bound | 6.11 | 10.21 | 4552.41 | 5896.29 | 31162.81 | 10515.52 | 10734.05 | 22650.19 |

Paired warm ratios and wins for the second method.

* median / bound 1.185× [1.173, 1.195], 7/7 wins.
* lpt_one / bound 1.007× [0.997, 1.026], 6/7 wins.
* robust / bound 1.017× [1.004, 1.030], 7/7 wins.

Collection alone on the unprimed consumer worker took 724.48 ms. Its 15861 items omitted only `tests/frame/indexing/test_setitem.py::TestDataFrameSetItem::test_setitem_with_ea_name[decimal]`. This diagnostic is separate from timed jobs.
