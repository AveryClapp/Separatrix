# D22 · multi-scenario scheduling on NumPy and SciPy

Protocol frozen before profiling. Run the upstream tests shipped in the
NumPy 2.2.5 and SciPy 1.15.2 wheels on CPython 3.12.16. Use NumPy
_core/tests/test_multiarray.py and test_numeric.py together, then SciPy
signal/tests/test_filter_design.py and test_signaltools.py together.
These are component suites. Keep upstream skips and expected failures.
Record all collected IDs, phase outcomes and durations. Abort on verdict
or collection drift. Require no unexpected failures.

Calibrate three serial processes per suite. Freeze their item durations
and IDs for seven subsequent randomized pairs per project (seed 2047,
NumPy first). This is holdout by run on a single release, without
cross-release prediction. Each job uses three fresh parallel processes,
each collecting the full suite and running its assigned items in original
order. Charge planning, launch, execution, serialization and validation.
Report cold wall adding all three calibration runs, plus warm paired
hybrid / scenario ratios, ranges and win counts. Require a paired median
of at least 5% lower warm wall with four wins in each project to recommend
switching. No timing-based exclusions. No known historical failures here.

Compare the D20 individual-item hybrid on median duration against this
alternative using the same profiles. Sort items by descending maximum
observed duration. Assign each to the worker minimizing the increase in
sum of squared worker loads across all three observations. Break ties by
worker index. For worker vector L and item vector x the marginal energy
is 2 L·x + x·x. The second term is worker-independent. This greedy
criterion penalizes coincident slowdowns without claiming optimality for
wall time. Each worker opens the same one suite, so identical setup terms
cancel from the choice. Keep planning cost in the comparison.

## Reproduction

Run from the repository root in a disposable environment with no credentials.
The live benchmark runs third-party tests and requires compatible wheels.
Use a fresh output path. It limits BLAS and OpenMP threading to one where
supported. Workers load the complete collection and run the indices from
the plan. The harness validates each phase against the first serial run
before accepting the timing. The archive retains one reference outcome
per item and timing vectors in worker order.

```sh
uv venv --python 3.12.16 build/large-env
P=build/large-env/bin/python
uv pip install --python "$P" -r research/shards/large/requirements.txt
"$P" -m research.shards.large.run build/d22-local.json
"$P" -m research.shards.large.report build/d22-local.json
```

Check the [archived results](RESULTS.md) offline from the repository root.
The standard library suffices. The report recomputes both plans from the
serial samples, verifies coverage and block order, and checks that the
reported job wall covers planning and the slowest measured process.

```sh
python3 -m research.shards.large.report | diff - research/shards/large/RESULTS.md
python3 -m unittest research.shards.test_sharding
```

The residual column subtracts the sum of pytest phase durations from
process elapsed time for the last worker by duration. It includes the
cost of profiling itself, including writing phase reports. Medians of
components need not add to the median total. Cold start assumes no
existing profiles but an installed environment. The paired ranges are
sample extrema. A single host and two suites limit generalization.
