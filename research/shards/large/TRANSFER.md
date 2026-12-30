# D23 · transfer across numerical library releases

Freeze before collecting new timings. Repeat the D22 file panel with the
same Python and dependency pins except NumPy 2.3.1 and SciPy 1.16.0 on
the target. Calibrate from scratch on NumPy 2.2.5 and SciPy 1.15.2
with three serial processes per project. Time pytest's whole item protocol
around setup, call and teardown to include dispatch overhead. Retain
phase sums separately. Map source IDs to target by exact name and use
each observation's median for unseen items. Discard removed IDs.

Compare D22 individual hybrid on phase sums against scenario energy
on whole protocol times. This is a composite test of scheduling and
measurement. A gain would need an ablation before crediting either.
Both arms pay for all three source profiles when cold and a fresh target
collection for each timed job. Charge mapping, scheduling, worker launch,
execution and verification. All workers use D22's full collection.
Use one serial target execution solely as an independent outcome oracle,
report its cost separately and never use its durations in the planner.
Require matching IDs, order and phase outcomes, including upstream skips.
Reject unexpected failures. No known failing revision is used.

Seven randomized pairs per project, seed 2048, NumPy then SciPy.
Report paired hybrid / candidate ratios, ranges and wins. Require at least
5% lower paired median warm wall time and four wins on each project
to recommend a switch. Report cold times too. D22 motivated this test.
The held-out units are releases of the same components.

## Reproduction

Install the pinned wheels in two fresh environments using the commands
below from the repository root. Use a disposable machine without credentials.
The output folder must contain no previous source or target records.
The source invocation saves profiles and the target invocation reads them.
The target's serial reference supplies only collection and outcome checks.
The planner receives the freshly collected target IDs and the source data.

```sh
uv venv --python 3.12.16 build/d23-old
uv venv --python 3.12.16 build/d23-new
req=research/shards/large/requirements.txt
sed 's/numpy==2.2.5/numpy==2.3.1/;s/scipy==1.15.2/scipy==1.16.0/' "$req" > build/d23-target.txt
uv pip install --python build/d23-old/bin/python -r "$req"
uv pip install --python build/d23-new/bin/python -r build/d23-target.txt
build/d23-old/bin/python -m research.shards.large.forward build/d23-local
build/d23-new/bin/python -m research.shards.large.forward build/d23-local
python3 -m research.shards.large.forward_report build/d23-local
```

The item and residual columns refer to the longest worker as in D22.
The item column uses reported phases in both arms. Whole-protocol timing
is enabled only in the source processes. The imbalance diagnostic was
added after launch. It measures the gap between the slowest process and
the average, assuming no change in total process work. It is descriptive,
since moving items can change fixture reuse, contention and total work.

## Interpretation

[Observed results](FORWARD.md) failed the switch criterion on both targets.
NumPy had little imbalance relative to its collection cost. On SciPy,
only 148 of 12,654 target IDs matched by exact name. Many parametrized
IDs acquired an explicit NumPy backend label. For example, the
test_real_manylens cases now start with `[numpy-`. An unmatched ID
does not imply a new test. Both D23 methods fell back to generic costs
for nearly the entire target. The experiment therefore measures transfer
under identifier churn. It cannot isolate the quality of the uncertainty
model. The offline audit reads the compressed records directly.

```sh
python3 -m research.shards.large.forward_report | diff - research/shards/large/FORWARD.md
python3 -m unittest research.shards.test_sharding
```
