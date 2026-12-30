# D153–155 · coalesce passing JUnit events

D148 revealed that pandas disables descriptor capture and requests
xunit2 output on every run. Measure whether processing three phase
reports for each passing case can be simplified. Keep the upstream
configuration and output file. Freeze before timing.

## Intervention

Specialize only local serial worker reports from the pinned
pytest 8.3.5 environment with total duration, no XML logging,
no prefix and xunit2. Buffer a consecutive passing setup and
call until teardown. For an ordinary all-pass triple, use one
testcase with pytest's address conversion, escaping, total
duration and passed count. Continue using pytest's suite writer.
Fall back to the original reporter for every other sequence,
including failed, skipped and expected-failure cases, metadata
and incomplete triples. Do not buffer the scheduler's event
timestamps or change the pytest protocol. No distributed pytest.

Check XML order, testcase identity, status, duration within
rounding tolerance and aggregate counts against phase evidence
on every job, charging parsing to both arms. Use a standalone
differential probe for properties, non-passing outcomes and
escaping. Keep files local and archive validation counts only.

## Evaluation

On index, mixed and pooled pandas in that order, use seeds
10153–10155 with seven shuffled blocks. Compare stock and fused
JUnit on both individual hybrid and the same live schedule as
D148–152. Retain the D141 directory cutoff, all checks and
timing boundaries. One attempt per panel after preflight. Stop
a panel on drift and retain misses. Require four wins and 2%
paired median target savings on both large live panels, with at
most 2% index regression and at most 5% regression in time to
first failed call. Report hybrid, source and calibration costs
separately. These panels share suites.
