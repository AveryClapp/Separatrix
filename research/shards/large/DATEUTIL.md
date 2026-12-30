# D33 · dependency-change feedback on pandas Series

D32 exposed three timezone failures while calibrating pandas 2.3.2
with python-dateutil 4.0.0. Run a controlled compatibility replay using
the exact D32R source suite and pins including six. Change only
python-dateutil from 2.9.0.post0 to 4.0.0. Use D32R source profiles
and phase outcomes as the passing baseline. Require only the following
call outcomes to change to failed, with all other phases identical.

* TestSeriesDescribe.test_describe_with_tz for dateutil/US/Pacific
* TestSeriesDescribe.test_describe_with_tz for dateutil/Asia/Singapore
* TestSeriesFillNA.test_fillna_datetime64_with_timezone_tzinfo

Abort on any discrepancy. This is a known compatibility failure,
selected after seeing the IDs. No claim of blind failure prediction.
Compare full-collection median hybrid and the D31 protocol beam with
and without a stable partition on each worker. Prioritize node IDs
containing the changed dependency's import name, dateutil. No oracle
or timing from the failing job enters the planner. Keep all items,
seed each as in D32R, finish execution after failure and validate order.

Use seven randomized blocks with seed 2058. Measure first failed call
report within pytest relative to job start, plus full wall including
verification, profile preparation and planning. Report cold time adding
the source profiles. Compare paired ratios, ranges and wins. Require at
least 5% lower paired median detection time with four wins against each
policy's original order to favor the heuristic here. Worker detection
does not measure delivery to a developer or hosted CI.

## Reproduction

From the repository root use a disposable environment without credentials.
The first three commands execute the compatibility replay against the
archived D32R source reference. Pick an unused output file. Offline
verification requires only the standard library.

```sh
uv venv --python 3.12.16 build/d33-env
uv pip install --python build/d33-env/bin/python -r research/shards/large/pandas-requirements.txt six==1.17.0
build/d33-env/bin/python -m research.shards.large.dependency build/d33-local.json
python3 -m research.shards.large.dependency_report build/d33-local.json
python3 -m research.shards.large.dependency_report | diff - research/shards/large/FEEDBACK.md
python3 -m unittest research.shards.test_sharding
```

The harness accepts pytest status 1 only in the feedback replay and
only when the worker's assigned IDs, complete phase outcomes and failed
call reports agree with the reference. It records monotonic timestamps
in each process and uses the shared local clock to measure elapsed time.
This experiment concerns a version combination. It does not establish
which package is responsible for the incompatibility.

## Interpretation

[All 28 jobs](FEEDBACK.md) reproduced the three known failures.
Dependency-first ordering reduced median hybrid detection from
1,211 to 1,004 ms and won all seven pairs. With protocol beam, the
same change reduced median detection from 864 to 849 ms, missing
the 5% threshold. One dependency-first beam run took 4,302 ms to
detect a failure and 4,862 ms to finish. It remains in the results.
The cause of this outlier is unknown. Two failing IDs name the
dependency explicitly, so this is a favorable test of name matching.
