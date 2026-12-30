# D114–115 · prioritize dependency mentions from current file bytes

D82 improved detection on the three known pandas failures, but
D83 found a separate collection to get historical IDs unaffordable
on the first job. Test a cold signal from the changed dependency
name alone. Freeze the rule before examining file matches.

Stream whole files as in D82. Stable sort descending byte size
within each of two groups, files containing the exact bytes
`dateutil` first, then all others. Give matching node IDs priority
within each file. Include reading all file bytes in planning.
No failed node names, target outcomes or saved profiles may enter
this policy. A literal can occur in comments, and parameterized
fixtures can inject names without any literal in the file.

D114 repeats D82 with individual hybrid, bytes, bytes_first, local,
hint and literal in seven shuffled blocks (seed 3108). Use D82's
oracle and all its checks. D115 tests transfer to all test_*.py
modules immediately inside tests/indexes/datetimes,
tests/scalar/timestamp and tests/arrays/datetimes on the same
pandas wheel. Sort paths lexically. These are held out from the
D82 failure panel. Use the same six arms, seed 3109, with fresh
D32R source profiles and serial target references. Keep the same
three workers. Verify ordered IDs and complete phases, ensure
every new failure is a passed source call that fails on the target,
and repeat the full target serial reference before benchmarking.
Reject any other change or unstable failure set. Retain a negative
discovery result if the suite has no eligible failures.

Report first failed call and full wall, including scratch costs.
Require at least four wins and 5% lower paired median detection
against bytes_first and local, with no more than 5% median wall
regression against either on both panels. Compare to hint on warm
and cold time separately. No early stop. The same version change
is shared across both panels, so this tests suite transfer only.

## D115 rejection and D116 extension

D115 stopped before scheduling. The 3,260 source tests calibrated
successfully, but the target produced setup errors in addition to
failed calls. A diagnostic repeat counted 44 passed tests changing
to failed setup with no call and successful teardown, and 133 to
failed call with successful setup and teardown. This violates the
frozen call-only rule. Retain D115 as a failed transfer.

D116 is a separate follow-up on the same 26 files. It has already
seen the counts and a setup error ID. Keep the D115 rule, seed,
methods, full coverage, source profiles and thresholds. Accept
only those exact two phase transitions with the observed counts.
Require two independent target executions to match every ID and
phase before timing, then require the same in every scheduled job.
Record and check both failure types with their timestamps. Report
time to first failed call as before and first error of either type
separately. Do not omit cases that fail during setup.

## Reproduction

Use [D32R](SERIES.md) for the source and [D33](DATEUTIL.md) for the
target. Start with fresh output paths. The D115 target deliberately
raises on the first unexpected setup error. The extended command
below records D116 after validating both serial runs. Omit the path
to the reporter for offline replay.

```sh
PY=build/d33-env/bin/python
"$PY" -m research.shards.large.literal series build/literal-series.json
python3 -m research.shards.large.literal_report series build/literal-series.json
build/series-2.3.2/bin/python -m research.shards.large.datetime_reference build/literal-dates
"$PY" -m research.shards.large.datetime_reference build/literal-dates --extended
"$PY" -m research.shards.large.literal datetime build/literal-dates/live.json
python3 -m research.shards.large.literal_report datetime build/literal-dates/live.json
python3 -m research.shards.large.literal_report datetime | diff - research/shards/large/LITERAL_DATETIME.md
```

The oracle has access to target verdicts solely for checking each
execution. The reporter replays the ordered file matches saved
during measurement. Rechecking those bytes requires the same wheel.
Scratch charges three passing serial runs and loading for the two
historical methods. This favors a history-free policy when a project
already has usable IDs. The warm comparison omits those costs.

## Results

[Series](LITERAL_SERIES.md) preserved all three failures in every
job. The only matching file was test_fillna.py. Literal missed the
fixture-mediated describe failures in its file ranking. First
detection took 843 ms versus 786 ms for bytes_first and 716 ms for
warm hint. It missed the criterion.

[Datetime](LITERAL_DATETIME.md) completed 42 jobs, each reproducing
133 failed calls and 44 setup errors. Literal reached a failed
call in 745 ms versus 1,256 ms for hybrid and 813 ms for bytes_first.
It saved only 0.03% at the paired median versus local, missing the
criterion. The historical hint achieved similar warm detection and
cost 7.85 s from scratch. All these failures arise in the same
dependency-change experiment. A count of failing tests cannot be
interpreted as a count of independent regressions.
