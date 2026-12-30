# D74 · reserve time for dependency matches

[D60](FOCUS.md) prioritized files mentioning dateutil literally.
The first failure came from another file with dateutil in generated
IDs. Before timing, freeze a replay using prior IDs. The [D33](DATEUTIL.md)
three failures are known. Six prior IDs contain dateutil across
test_interpolate.py and test_describe.py, including two known failures.
This experiment can measure response to a dependency signal but cannot
establish unseen regression prediction.

Start at D42's robust whole-file map. In each of three prior protocol
scenarios estimate worker completion as all assigned protocol time
plus 50 µs per assigned item for collection. Estimate the time to
finish dependency matches by that same collection charge plus just
the assigned matching protocol times. Ignore workers with no matches
for this second metric. Minimize the worst match time across workers
and scenarios, breaking ties by worst full completion. Require predicted
worst full completion within 5% of the original robust map. Use four
best-improvement passes over the D70 move/swap neighborhood, keeping
three nonempty workers. Use only prior IDs and protocol timings and
the literal dependency name. Preserve the original map if no ID matches.

Compare D42's methods in order then prefix and prefix_first. Use
the D42 environment, archive charges, stable dependency-first ID
order for methods ending in _first, exact phase and failure checks
and three workers. Run all tests through completion. Use seven shuffled
blocks with seed 2099. Measure first failure from launch through
the first failed call report. Require four wins and 5% lower paired
median warm detection against every control and at most 5% higher
paired median full wall than robust_first to favor prefix_first.
Include the cost of search. Keep cold comparisons with bytes_first.
