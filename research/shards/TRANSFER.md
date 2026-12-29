# D18 · long-suite transfer

D17 gave the same plan as whole-suite scheduling. Before collecting new
durations, add the complete pytest collection of tests/test_more.py from
more-itertools/more-itertools. Use target a49d0c5db3087f8788b0c0c9cf11769e1240850d
and its first parent dee080e17b6f9130c3e381f49578caa258e08a36. Use the
target test file unchanged for both. The suite contains upstream waits,
random jitter and threads. No sleeps are introduced by the benchmark.

Use the D17 repaired panel plus this project, all passing. Repeat D17
profiling on the parents. Use nine contiguous equal-count chunks in the
new project and three in each other project. Compare whole, LPT, exact
and a stronger hybrid that splits only suites longer than the average
single-copy workload per worker. Schedule those chunks by decreasing
duration with setup-aware placement, then LPT the remaining whole suites.
Tie-break by input order and worker index. Freeze the D17 search budget
of 100,000 nodes. Report any unproven bound. Use seven randomized
three-worker blocks with seed 2043, preserving D17 timing and evidence
requirements. Primary comparator is hybrid. A strict majority of wins
and paired median hybrid / exact above one are required. Do not select
a favorable split or remove a failed item after observing timings.
