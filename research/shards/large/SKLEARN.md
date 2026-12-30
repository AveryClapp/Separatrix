# D38 · transfer beyond the scientific array suites

Freeze before measuring scikit-learn 1.7.1 and 1.7.2. Test whether D36
selective replication generalizes to a new project after D37's known
groupby panel. Use the D22 environment plus joblib 1.5.2,
threadpoolctl 3.6.0 and the appropriate scikit-learn wheel.

Use the following files in order under sklearn, with test_NAME.py names.

* preprocessing/tests — common, data, discretization, encoders,
  function_transformer, label, polynomial, target_encoder
* metrics/tests — classification, ranking, regression

Keep upstream skips, pytest configuration and parallel test behavior.
Set the upstream global random seed to 42. Apply D25R per-ID NumPy
seeding and D34 worker isolation. Use the three prior byte-sharded jobs,
separate verification reference for each release, fixed three workers,
and strict checks for ordered IDs and all phases. No failing revision
is designated. Abort on any unexpected outcome.

Repeat the unchanged D36 algorithms and accounting on seven new blocks,
seed 2063. Compare full cyclic, byte placement, full median hybrid,
whole-file LPT, protocol beam and selective replication. Compute routes
from prior observations only, except the byte arm which uses live file
sizes. Charge routing, profile I/O, execution and checks. Report paired
warm ratios, ranges, wins, first use and scratch time. Require four wins
and 5% lower median paired warm wall over every alternative to favor
selective replication. Compare protocol beam against median hybrid and
LPT as secondary endpoints. No changes after observing target outcomes.

## Reproduction

Run these commands from the root on an isolated host without credentials.
They install pinned wheels and execute upstream code. Use fresh paths
for the environments and output directory. The two serial references
are used to check coverage and verdicts only. The first invocation
records three byte-sharded source jobs. The second uses those timings
to place work on the new release. Each worker is a fresh process.
Any internal parallelism in upstream tests remains part of its cost.

```sh
for v in 1.7.1 1.7.2; do
  uv venv --python 3.12.16 "build/sk-$v"
  uv pip install --python "build/sk-$v/bin/python" -r research/shards/large/requirements.txt "scikit-learn==$v" joblib==1.5.2 threadpoolctl==3.6.0
done
build/sk-1.7.1/bin/python -m research.shards.large.sklearn_transfer build/sk-local
build/sk-1.7.2/bin/python -m research.shards.large.sklearn_transfer build/sk-local
python3 -m research.shards.large.sklearn_report build/sk-local
```

First use adds loading and reconstructing the prior timing vectors.
Scratch also charges the three historical jobs to timing-based methods.
Neither charge applies to byte or cyclic placement. Warm wall includes
all per-job costs from planning through completion and validation.
The local measurement excludes installation and serial reference runs.

## Results and limitations

[Selective placement](SKLEARN_RESULTS.md) reproduced the LPT file
map exactly. The two tied on paired warm wall. The median paired
speedup over full individual hybrid was 1.313× for selective and
1.251× for protocol beam, with seven wins for each. The LPT control
prevents attributing the gain to uncertainty modeling. From scratch,
byte placement won because it incurred no prior timing runs. All
2,242 target item names matched the previous release and 249 items
were skipped or expected failures. This is a local component benchmark
with exact name transfer. It does not test project-wide CI.

```sh
python3 -m research.shards.large.sklearn_report | diff - research/shards/large/SKLEARN_RESULTS.md
python3 -m unittest research.shards.test_sharding
```
