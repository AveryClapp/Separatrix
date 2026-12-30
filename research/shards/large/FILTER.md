# D110–113 · reuse the warning configuration between tests

D109 found little imbalance left in live scout on mixed pandas.
A diagnostic cProfile run of three scout workers on the pandas
index target counted 317,752 calls to warnings.filterwarnings
for 12,447 items and 0.676 aggregate profiled seconds inside it.
Profiling changes timings. Treat these numbers as motivation only.

## Frozen design

Test an opt-in, process-local one-entry cache for pytest 8.3.5
on CPython 3.12. Key by ordered incoming warning filters and both
ordered pytest configuration lists. On a miss let pytest perform
the transformation. On a hit restore its output in place and
invalidate warning registries. Every item still runs pytest's
warning capture, per-item marks, fixture protocol and report hooks.
No mutation of wheel sources or suppression of warnings. Limit
this experiment to single-threaded warning configuration with
stable warning categories. Do not enable the patch in normal CI.

On D104 indexes, D105 numerical and D108 mixed pandas, reuse the
same paired source observations. Shuffle individual hybrid, scout,
cached scout, robust live and cached robust live in seven fresh
blocks per target, using D104–108 seeds plus 1000. Count hits and
misses in each cached worker. Rerun an independent serial target,
verify against the archived reference, and reuse every live check.
Charge first use and scratch costs as in D104–108. Require four
warm wins and 5% paired median wall savings for each cached method
against its own control on each panel to recommend adoption.
Report negative outcomes and distinguish gains against hybrid from
the marginal effect of caching. No designated failures here.

For D113 replay the three known D82 pandas failures using seed 3107.
Shuffle hybrid, bytes, bytes_first, hint and cached hint. Compare
first failed call, full wall, and scratch costs with D82's load and
calibration rules. Require all historical IDs, phase verdicts,
failure identities and report timestamps. Require four wins and
5% lower paired median detection than uncached hint, with at most
2% paired median full-wall regression. No unseen failures are tested.
