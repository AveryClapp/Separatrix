# D43 · uncertainty without timing history

Freeze before measuring previously unused pandas suites. D41's one-run
placement needed five jobs to repay calibration versus file size. Test
a cold route using three cheap descriptions of each target file. Use
D32R environments (2.3.2 → 2.3.3), three workers, D34 calibration,
verification and stage accounting. Under tests/FOLDER/test_NAME.py use
the following in order.

* indexing — at categorical chaining_and_caching check_indexer coercion
  datetime floats iat iloc indexers indexing loc na_indexing partial scalar
* indexing/multiindex — chaining_and_caching datetime getitem iloc loc
  multiindex partial setitem slice sorted
* reshape — crosstab cut from_dummies get_dummies melt pivot pivot_multilevel
  qcut union_categoricals util
* reshape/concat — append append_common categorical concat dataframe
  datetimes empty index invalid series sort
* reshape/merge — join merge merge_asof merge_cross merge_index_as_string
  merge_ordered multi

Use raw byte length, zlib level 1 compressed length and a marker count
(one plus literal occurrences of def test_ and .parametrize in bytes).
Compression discounts repeated text. Markers approximate the number of
tests without importing the suite. Neither measures runtime directly.
Normalize each column to shares of its total. For any convex mixture
of columns, worst worker share equals the largest worker-column share
when maximized over mixtures and workers. Try greedy placement on
this bound. Sort files by decreasing maximum share then assign to
minimize the destination worker's resulting maximum share, breaking
ties by its sum then index. Use manifest order for file ties.

Use D36's six controls then D40 robust, compressed (LPT by compressed
length), blend (LPT by sum of normalized shares), minimax (bound).
Charge reads, compression and routing to the relevant jobs. These
three new arms need no history. Shuffle from this order with seed
2068 in each of seven blocks. Favor minimax for cold starts only
with four wins and 5% lower paired median wall versus each no-history
control. Also compare warm against hybrid and robust. Keep every
upstream skip and abort on unexpected verdicts. No known failing
revision is designated for this panel.

## D43 aborted and D43R amendment

The first 2.3.2 reference had 403 setup errors and one failed call.
With cacheprovider disabled, the coercion class fixture cannot read
pytest's last-failed option. With that provider restored, the fixture
checks that the session contains every dtype combination. Splitting
that file into individual tests violates this assumption. Keep the
original checks and verify test_coercion.py separately as an intact
suite on both releases. Exclude that file from all timed arms. The
remaining failure was test_qcut_binning_issues, which needs cut_data.csv
omitted from the wheels. Restore the exact file from each matching
pandas release tag before collecting either reference. The two CSV
files have the same SHA-256 digest. Keep the entire qcut file.

This amendment precedes all target measurement. No aborted timings
enter the analysis. Use fresh paths and the remaining 52 files in
manifest order with all other rules unchanged.
