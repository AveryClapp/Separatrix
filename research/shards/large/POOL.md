# D40 · shared process setup across releases

Freeze before timing scikit-learn 1.7.2 → 1.8.0. Combine D39 then D38
in their specified file orders. These are familiar suites on a new
target release. Retain D39's environments except for wheel versions,
three workers, independent serial references, three historical byte
jobs, all verdict checks and stage accounting. No failure is designated.

D39 suggests the first parallel mutual information test starts a process
pool that RFE can reuse. The 1.7.2 byte route puts both files together.
Use that observed combined cost directly. Treat the two files as a
single unit on the target. Schedule units by descending worst historical
total including 50 µs collection per item. Place each on the worker
minimizing its resulting maximum load across the three historical
scenarios, breaking ties by total then worker number.

Run the six D36 methods then robust (same algorithm without grouping),
apart (move only mutual information from the grouped plan to the
lightest other worker by worst predicted load), pool (grouped). Shuffle
each of seven blocks from this order with seed 2065. The apart intervention
keeps the RFE worker and all its other files fixed. Compare RFE item time,
RFE worker process time, total worker time and wall. Check whether any
local savings survive the change in balance. This tests placement and
does not directly observe pool creation. The affinity is manually
specified from D39, so the experiment cannot establish automatic discovery.

Require at least four wins and 5% lower median paired warm wall against
every control to recommend pool. Report ranges, loading, planning,
calibration and scratch costs. Abort on unexpected verdicts.
