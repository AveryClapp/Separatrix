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

## Reproduction

Use the [D32R pinned environments](SERIES.md). From the repository
root, set panel to array or window and use a fresh output directory.

```sh
panel=array
for version in 2.3.2 2.3.3; do
  build/series-$version/bin/python -m research.shards.large.slack "$panel" "build/slack-$panel" || exit 1
done
python3 -m research.shards.large.slack_report "$panel" "build/slack-$panel"
python3 -m research.shards.large.slack_report "$panel" | diff - "research/shards/large/SLACK_$(echo "$panel" | tr a-z A-Z).md"
```

The last command uses the compressed archive alone. The median row
uses individual hybrid with three prior protocol timings per test.
First use includes history loading and reconstruction where applicable.
Scratch also charges source jobs. Serial reference jobs are separate
experimental controls. All comparisons use local three-worker runs.

## D55 result

[Array report](SLACK_ARRAY.md) · 62 files and 5,141 items per job.
Slack beat warm individual hybrid in seven of seven blocks at 1.117×.
Sharing three files reduced the largest measured private share from
62.44% to 39.60% compared with sharing one, still above the 29.71%
proxy estimate. Even the estimate missed the threshold at the cap.

The cold criterion failed. Blend won all seven blocks against slack
with 1,161 ms median versus 1,197 ms. Slack collected 2,024 extra
items and cut median worker wall spread, but that balance did not
pay for replication. Warm whole-file LPT took 1,066 ms and cost
4,758 ms from scratch. Keep slack experimental.

## D56 result

[Window and resampling report](SLACK_WINDOW.md) · 20 files and
10,712 items per job. All 84 jobs preserved the serial verdicts,
including 124 skips or expected failures. No test IDs changed between
releases, so these panels test transfer to unseen suites with stable IDs.
Neither contains a designated failure for feedback timing.

Slack beat warm individual hybrid 7/7 at 1.059× and static blend
7/7 at 1.180×. It took 3,640 ms including 3.64 ms of preparation.
Whole-file LPT won warm at 3,589 ms but required 14,861 ms of
calibration from scratch. Single won cold at 3,606 ms, beating slack
in six blocks. The cold criterion failed again.

One shared file already left the largest private worker with 24.89%
of measured phase time. Sharing a second added 1,776 collection
entries and reduced the median process spread by only 9.49 ms.
The threshold overestimated the need for sharing here and underestimated
it on arrays. The next decision to test is whether the marginal reduction
in finish time covers extra collection, including the option to share
nothing. These two panels are now development data for that decision.
