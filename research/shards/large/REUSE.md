# D27 · learn from completed parallel jobs

Before installing the next release, freeze a forward test on SciPy
1.16.1 with NumPy 2.3.1. Keep D26 files, seeds, worker count, verification
and thread limits. Reconstruct prior durations in collection order from
the first three cyclic SciPy 1.16.0 jobs archived by D26. They already
executed all items and recorded phase sums. Do not use D26 serial
profiles or any target duration. Assume existing parallel jobs, with
no new training runs. Record the full time of those jobs separately
and the cost of rebuilding profile vectors. Include archive loading and
reconstruction in a conservative first-use figure for profiled policies.

Shuffle seven blocks with seed 2052. Compare cyclic, hybrid using only
the first prior job, hybrid with medians of three jobs, and scenario
energy with the same three phase-sum observations as median hybrid.
All profiled arms use D26 aliases, per-sample median fallback and fresh
profile publication. Use zero fixed setup in the hybrid planner because
all workers open one suite and setup is identical in the model. No
prior process wall is attributed to any single item. Report paired
warm ratios, ranges and wins. Require four wins and 5% lower paired
median wall against three-job hybrid and cyclic to recommend scenario.
Treat prior jobs as sunk only when users already have those records.
This is a new patch release of previously seen components. There is
no historical failure oracle. Reject any unexpected failure.

## Reproduction

Run from the repository root on a disposable host without credentials.
The live job reads the committed D26 archive and executes upstream tests.
Use a fresh output path.

```sh
uv venv --python 3.12.16 build/d27-env
sed 's/numpy==2.2.5/numpy==2.3.1/;s/scipy==1.15.2/scipy==1.16.1/' research/shards/large/requirements.txt > build/d27-req.txt
uv pip install --python build/d27-env/bin/python -r build/d27-req.txt
build/d27-env/bin/python -m research.shards.large.reuse build/d27-local.json
python3 -m research.shards.large.reuse_report build/d27-local.json
```

All D26 alias, seed, phase and worker agreement checks still apply.
The first policy receives only one vector for publication and planning.
The first-use figure charges it for loading the whole D26 archive and
reconstructing all three vectors, as done once by the harness. The
scratch estimate for this policy adds just the first historical job.
Neither estimate includes installation or running the verification oracle.

## Interpretation

[Scenario placement](HISTORY.md) won six pairs against median hybrid
and six against cyclic. Median paired speedups were 1.006× and 1.013×.
Neither cleared 5%. Even with 5,106 exact timing matches, differences
in the slowest worker's item times were partly offset by its residual
costs. A single prior job was competitive. This panel provides no
reason to run extra calibration jobs solely for scheduling.

```sh
python3 -m research.shards.large.reuse_report | diff - research/shards/large/HISTORY.md
python3 -m unittest research.shards.test_sharding
```
