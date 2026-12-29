# D3 · time to first failure on historical functional regressions

Freeze this plan and [revision manifest](cases.json) before profiling or
running any candidate. D1 and D2 measured detection at fixed pair budgets.
Here the unit is one real pytest item, executed by the upstream test runner.
This convenience sample was selected by inspecting upstream commit messages
and diffs for reversible, non-security functional errors with runnable tests.
It does not estimate prevalence or generalize to arbitrary projects.

## Cohort and test contracts

Use each exact introducing commit B, its first parent G and a subsequent
upstream fix F. All three use an identical test file per case. Require a
clean G and F and at least one ordinary failing test call on B. A collection
error, unexpected skip, setup or teardown failure, missing import, or
different node IDs invalidates the case. Record exclusions and any necessary
compatibility changes. Never use B outcomes to rank or select tests.

- Humanize, byte formatting. Use F's filesize tests. Both follow-up fixes
  share one introducing commit, so count this once.
- Click, command chaining at end of input. Use the original G chain tests,
  including the assertion modified at B. Exclude expected failures.
- attrs, replacement of nested instances. Use F's functions tests excluding
  Hypothesis-generated cases to remove stochastic workloads.
- Packaging, version comparison after copying a release. Use G's version
  tests plus F's two regression cases and their import. Omit the two
  exhaustive Cartesian comparison methods before collection to bound
  collection overhead. Do not cap the remaining parameterized tests.

The files target affected components. They are not full project suites.
Three suites include future tests backported to G for this replay. In those
cases the oracle was not available at the historical commit. Report the
pre-existing Click suite separately. No fitted hyperparameters or synthetic
edits.

## Baseline information and methods

Use a research-only Python adapter. On G, trace ordered source line events
inside the changed production module during each test call. Use qualified
function names and changed AST bodies (including nested code). No B execution
or fix information enters the ranking. Pair each item with its immediate
predecessor and successor in the frozen collection, omitting missing neighbors.
Use Separatrix's existing bucketed edge distance per source function. The
sensitivity score of a test is the average over neighbors of the sum of those
distances in changed functions reached by that test. Break ties by number of
changed functions reached and then original order. All methods retain the
full eligible suite. This measures a Python adaptation, not LLVM throughput.

Compare against collection order, seeded random order, shortest recorded G
duration, total distinct line coverage, greedy additional line coverage
(reset when exhausted), and changed function coverage. Coverage methods use
the same module and G traces. See [Rothermel et al.](https://courses.cs.umbc.edu/undergraduate/345/spring12/mitchell/readings/testCasePrioritization-AnEmpiricalStudy.pdf)
for the total and additional prioritization families. All deterministic ties
use original order. Measure prior durations on a separate untraced G run.

## Timing and decision

First run G, B and F completely to verify contracts. Then use seven blocks per
case, each containing one fresh uninstrumented B pytest process per policy
with stop-on-first-failure. Shuffle policy order and random test permutations
with seed 42. Keep one worker, no external plugins, fixed hash seed, local
files and warm OS caches. Require every timed failure to belong to the full B
failure set. Record wall time from process launch through the first failed
call report, including imports, collection, ordering and test execution.
Exclude teardown and process shutdown. Record test-loop time from the first
test setup and one-based failing rank separately. Use a monotonic clock.
Report ordering overhead including deserializing required cached data,
and separate full baseline profiling time. Cold sensitivity cost adds
one traced G run to warm time. Compare with both warm and cold alternatives.

Primary metric is median warm wall time per policy and case. Summarize
paired per-case ratios by geometric mean and report raw observations.
Advance only if sensitivity wins against collection order and changed
coverage on a majority of validated cases, geometric mean time is at least
10% lower than both and no case regresses by more than 25% against either.
Require at least three validated repositories. Repetitions measure noise,
not independent bugs. The cut remains excluded given D1/D2. Report negative
results, and leave production ordering and merge criteria unchanged.
