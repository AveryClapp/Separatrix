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
