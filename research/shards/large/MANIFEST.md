# D61–62 · count fixtures without timing tests

D59R's syntax model missed thousands of fixture-generated items.
Freeze two unseen pandas panels before measurement. Collect IDs once
on 2.3.2 in a separate pytest process with --collect-only. Store
only per-file counts for routing and verify collection against the
source reference. Charge collection, counting and manifest publication
from scratch. Charge reading the small manifest and target file sizes
in each target job. No target IDs or duration observations enter the
new planners. Test on 2.3.3 with the [D32R environments](SERIES.md).

Use three controls for this hypothesis. Count assigns whole files
by descending prior item count. Mixed does the same by the average
of count share and target byte share. Largest uses mixed placement
but reserves the file with most prior items for a shared FIFO.
Use original shares throughout and manifest then worker index ties.

For the candidate, hedge, compare mixed with every possible single
shared file. In each of the two normalized proxies allow any one
file's work to double. For each scenario take the larger of maximum
private load and total work divided by three. Add one quarter of
the shared file's nominal count share for replicated collection.
Minimize the worst score. Prefer no queue on ties then manifest order.
This assumes divisible shared work and an uncertain proxy for cost
per item. Use D55 batches of eight after private files.

Keep [D55's](SLACK.md) serial references, individual seeding, three
isolated workers, full ownership and phase checks, and upstream skips.
No designated failures. Abort on unexpected results. Use D36's six
controls, then reserve_one, slack, budget, count, mixed, largest,
hedge. Shuffle seven blocks. Require at least four wins and 5% lower
paired median warm wall against every control to favor hedge on each
panel. Report scratch separately including one source job for
reserve_one and three for other timing methods. No cache flush.

* D61 extension, seed 2086. Use tests/extension/test_*.py excluding
  the optional test_arrow.py, plus all test_*.py under array_with_attr,
  decimal, json and list, sorted by relative path.
* D62 containers, seed 2087. Use tests/frame and tests/series test_*.py
  directly in each folder and its indexing subfolder sorted by relative
  path. Exclude frame/test_arrow_interface.py (optional Arrow),
  frame/indexing/test_where.py (Hypothesis), frame/test_query_eval.py
  (expression evaluation) and frame/test_repr.py (display environment).

## Implementation and reproduction

For each candidate and proxy, the worst private load on each worker
is its sum plus its largest file. The worst total is the panel sum
plus the largest file anywhere. Take the maximum of these bounds
after dividing total by three. Maximizing over shocks commutes with
taking the maximum, even when the maximizing files differ. The
penalty is constant within a candidate. Integer cross multiplication
keeps ties exact. The tests compare the shortcut to explicit scenarios.

From the repository root use a fresh directory per panel. Set panel
to extension or containers. The last command replays archived results
without the test dependencies. The median row is individual hybrid.
First use adds timing history reconstruction where applicable. Count
methods already include manifest loading in warm time. The serial
validation jobs are separate controls.

```sh
panel=extension
for version in 2.3.2 2.3.3; do
  build/series-$version/bin/python -m research.shards.large.manifest "$panel" "build/manifest-$panel" || exit 1
done
python3 -m research.shards.large.manifest_report "$panel" "build/manifest-$panel"
python3 -m research.shards.large.manifest_report "$panel" | diff - "research/shards/large/MANIFEST_$(echo "$panel" | tr a-z A-Z).md"
```

## D61 result

[All 91 jobs](MANIFEST_EXTENSION.md) matched the serial reference for
18,035 items including 4,921 skips or expected failures. Four new IDs
changed one file's count. Collecting and publishing the prior counts
took 864 ms versus 24.27 s for three prior execution profiles.

Hedge shared the same 6,677 items as largest. It beat count in all
seven blocks at 1.217× but lost to warm individual hybrid in five
(0.967×) and to selective in all seven. Selective had the best
warm median at 7.28 s. Cyclic won from scratch at 8.10 s. The
adoption criterion failed.

The number of items missed a large difference in per-item costs.
The 4,919 skipped or expected failure items on the source release
accounted for 10.09 s of aggregate protocol time per job, including
9.34 s outside setup, call and teardown. The other 13,112 items
spent only 1.34 s outside those phases. These are sums over workers
and describe an association with outcomes. They do not isolate
which pytest hooks caused the difference. No outcome labels entered
the count planners.

## D62 result

[All 91 jobs](MANIFEST_CONTAINERS.md) matched the independent serial
reference across 14,803 items, including 653 skips or expected failures.
There were 14 new and two removed IDs. Three of 53 file counts changed.
Acquiring the count manifest took 1.01 s versus 12.27 s for three
execution profiles. Neither holdout had a designated failure for
feedback timing.

Hedge beat warm individual hybrid in all seven blocks at 1.103×
and beat static count in all seven at 1.077×. Its 4.49 s median
included 1.40 ms routing. Whole-file LPT won warm at 4.04 s.
Byte placement won from scratch at 4.16 s versus 5.50 s for hedge.
The adoption criterion failed. As on D61, hedge chose the exact
same route as largest, so differences between those methods do
not demonstrate a benefit from the uncertainty model.

These results favor measuring full protocol overhead explicitly.
On this panel the 653 prior skips or expected failures spent 1.42 s
outside phases compared with 1.53 s for the other 14,138 items.
A prior outcome summary may help explain why very accurate collection
counts still fail to predict worker cost. It would require execution
history and must be compared with one-profile scheduling.
