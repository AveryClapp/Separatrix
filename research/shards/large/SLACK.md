# D55–56 · reserve work without a history

Freeze both panels before timing. D52–53 cut duplicate collection
but even one calibration could cost more than a target job. Use the
three D43R target file proxies (bytes, compressed bytes and markers)
to leave spare capacity on each worker for a shared FIFO queue.
This is a local scheduling experiment with no cache flush.

Normalize each proxy to shares of its panel total. Move the file with
largest maximum share to the shared queue. Assign remaining files
by descending sum of original shares to the lightest worker by that
sum, with manifest and worker index ties. If any worker has more
than 7/24 of the panel under any proxy, move the next highest peak
file to the queue and reroute. Stop at three shared files or three
remaining private files. The margin leaves one eighth of each
worker's equal share free even under a convex mixture of the
proxies when the threshold is achieved. The cap can prevent that.
The proxies can miss costly tests. Compare with stopping after one
file. Each worker finishes private work in manifest order, then
claims batches of eight shared tests in manifest order. Charge file
reads, compression, routing, claims, fixture teardown and validation.
No source timings or target reference IDs enter either planner.

Use D32R environments and pandas 2.3.2 → 2.3.3. Keep all upstream
skips, individual seeding, three isolated workers and the independent
serial references and phase checks from D52. Abort on unexpected
results. No known failures are designated. Compare the D36 six methods
then compressed, blend, full FIFO, reserve_one, single and slack.
Shuffle seven blocks from this order with seeds 2080 and 2081.
Require four wins and at least 5% lower paired median wall versus
each no-history alternative to favor slack cold on each panel.
Report warm comparisons with individual hybrid and reserve_one.
Charge one calibration to reserve_one and three to the other
history methods when starting from scratch.

Use tests/FOLDER/test_NAME.py in order on these previously unused
panels. No parameter changes between panels.

## D55 arrays

* arrays/boolean — arithmetic astype comparison construction function indexing logical ops reduction repr
* arrays/categorical — algos analytics api astype constructors dtypes indexing map missing operators replace repr sorting subclass take warnings
* arrays/floating — arithmetic astype comparison concat construction contains function repr to_numpy
* arrays/integer — arithmetic comparison concat construction dtypes function indexing reduction repr
* arrays/interval — astype formats interval overlaps
* arrays/masked — arithmetic function indexing
* arrays/sparse — accessor arithmetics array astype combine_concat constructors dtype indexing libsparse reductions unary

## D56 windows and resampling

* window — api apply base_indexer cython_aggregations dtypes ewm expanding groupby pairwise rolling rolling_functions rolling_quantile timeseries_window
* resample — base datetime_index period_index resample_api resampler_grouper time_grouper timedelta
