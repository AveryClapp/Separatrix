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

## Reproduction

Create fresh [D32R environments](SERIES.md) through the installation
step. Use the repository root and fresh output paths. This script
restores the matching upstream fixture inside each disposable wheel
environment and checks the separate class fixture before measurement.

```sh
set -e
for v in 2.3.2 2.3.3; do
  py="$PWD/build/series-$v/bin/python"
  pkg=$("$py" -c 'import sysconfig; print(sysconfig.get_path("platlib") + "/pandas")')
  csv="$pkg/tests/reshape/data/cut_data.csv"
  mkdir -p "$(dirname "$csv")" "build/intact-$v"
  curl -fsSL "https://raw.githubusercontent.com/pandas-dev/pandas/v$v/pandas/tests/reshape/data/cut_data.csv" -o "$csv"
  echo "9f15829aaeb7a0314ced45f69575c735c3bc1e49fa8fb2676046ea677b7e016d  $csv" | shasum -a 256 -c -
  (cd "build/intact-$v" && PYTHONPATH="$OLDPWD" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONHASHSEED=0 "$py" -m pytest -q -o cache_dir="$PWD/cache" -p research.shards.large.fft_seed --rootdir "$pkg" "$pkg/tests/indexing/test_coercion.py")
done
for v in 2.3.2 2.3.3; do
  "build/series-$v/bin/python" -m research.shards.large.entropy build/entropy-local
done
python3 -m research.shards.large.entropy_report build/entropy-local
python3 -m research.shards.large.entropy_report | diff - research/shards/large/ENTROPY_RESULTS.md
```

The offline audit regenerates routes from archived feature vectors,
checks all raw lengths against the independent byte arm and checks
agreement across blocks and methods. Recomputing compressed lengths
from source requires the original wheels and compatible zlib.

## Results

[All 70 timed jobs](ENTROPY_RESULTS.md) matched the 6,634-item target
reference including 76 skips or expected failures. The separate
coercion runs each passed 403 tests with 22 expected failures.

Minimax missed the adoption criterion. It kept each estimated worker
share below 34.5%, yet one worker accounted for a median 45.3% of
phase time. Under byte placement test_pivot.py alone contributed 24.7%
of phase time. No proxy assigned it more than 7.9%. Balancing the
proxies cannot compensate for this missing information.

The equal-weight blend was fastest from scratch at 2.56 s. In an
exploratory comparison it beat bytes 7/7 at 1.095× and individual
hybrid 7/7 at 1.125× paired median warm speedup. Robust whole-file
placement was fastest warm at 2.41 s with 8.32 s of prior calibration.
These local measurements include fresh worker processes. Cold means
no timing history, with no attempt to flush the filesystem cache.
