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

## Reproduction

Use the [D141 environments](DIRECTORY.md). Every target worker
gets its own directory. The worker's phase ledger is written by
the existing plugin independently of the JUnit writer. The
coordinator parses the resulting test-data.xml before returning
a verdict. Require the same test order, converted pytest names,
status tags and suite totals. Allow 502 microseconds of duration
difference for rounding the three phase times in microseconds
and the total in milliseconds. The offline audit reconstructs
status totals per shard. Rechecking actual XML requires a fresh
measurement. XML parsing is included in wall outside process time
and can overlap across workers.

```sh
for spec in 'index d33-env' 'mixed series-2.3.3' 'pooled series-2.3.3'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.junit_probe || exit 1
  "build/$2/bin/python" -m research.shards.large.transfer_cache "$1" "build/xml-$1.json" --junit &&
    python3 -m research.shards.large.capture_report "$1" "build/xml-$1.json" --junit
done
```

The isolated probe compares both XML trees after removing timing
attributes. It exercises escaped parameters, a property, skip,
expected failure, call failure, setup error and teardown error.
The large-panel checker assumes one testcase per scheduled ID
and rejects double-failure XML with additional testcases.

## D153 · historical dateutil change

[All 28 target jobs](JUNIT_INDEX.md) preserved 12,447 verdicts,
18 failed calls and two setup errors. Both fusion arms used the
fast path for a median 12,054 cases per job. Paired completion
savings were 2.71% on live dispatch and 3.09% on hybrid. Both
won all seven blocks. Including the prior job reduced these gains
to 1.24% and 1.54%.

Live time to first failed call regressed 2.29%, inside the 5%
tolerance. Medians were 593 ms with fusion and 580 ms with stock.
Fixture priority with stock reporting reached that event 54.99%
earlier than individual hybrid with stock reporting. Faster
completion does not imply faster feedback.

## D154 · stopped on the fifth mixed block

The first four complete blocks each matched 51,741 source and
51,911 target verdicts. During the fifth block a target worker
failed the call to
`tests/base/test_unique.py::test_unique_bad_unicode[index]`
on pandas 2.3.3. Unique returned two copies of the lone surrogate
instead of one. The traceback shows live dispatch. The two live
arms in this block used stock and fused XML. The exception did
not retain the active arm, so attribution to one would be unsafe.

D144 had the same unexpected cardinality on the Series variant
in the 2.3.2 source scout, without XML fusion. The recurrence
crosses releases and object types. D147's completed repeat did
not resolve it. No retry, case exclusion or four-block speed
estimate is used. The overall promotion criterion cannot pass.
The partial archive retains all four complete blocks. Normal
reporting rejects it. The checkpoint test checks their seeded
order, XML evidence, scheduling, properties and verdict coverage.

```sh
python3 -m unittest research.shards.test_sharding.PlannerTest.test_stopped_junit_checkpoint
```

## D155 · pooled pandas

[All 28 jobs](JUNIT_POOLED.md) matched 34,671 verdicts and XML
records. The fused arms combined a median 33,396 passing triples
per job. Live completion improved by 1.17% in four wins, short
of the 2% goal. Hybrid improved by 2.08% in five wins. Including
the required prior job reduced those gains to 0.56% and 1.09%.
With stock reporting, live scheduling saved 15.62% against hybrid.

Retain stock JUnit. The optimization missed the pooled threshold,
mixed failed a verdict check and index feedback regressed slightly.
No scheduling or reporter defaults changed.
