# D29 · can a simple file rule reproduce D28?

Exploratory ablation after observing the D28 route. Use the same
SciPy 1.16.2 files and D28 serial verification reference. This is a
known panel. Encode the observed split as a static manifest. Workers
zero and one collect filters, worker two collects interpolation and
morphology. Assign items cyclically within each file's workers.
No calibrated timings, source ID lists or serial collection are
provided to either cyclic control. The static manifest benefits from
human knowledge of the D28 outcome. Its creation cost is excluded.

Compare full cyclic, static cyclic and D28 routed hybrid in seven blocks
with seed 2054. Use the same per-ID seeding, checks and timing boundaries.
Charge routed hybrid for source reconstruction on first use and historical
jobs from scratch. Report paired warm ratios, ranges and wins. Require
at least 5% lower paired median and four wins over static cyclic to
recommend timing-based routing on this panel. No generalization claim.

## Reproduction

Use the [D28 environment](ROUTE.md) for live execution. Run from the
repository root with an unused path. The final two commands are offline
checks of the committed records. Preparation includes routing. Worker
planning is summed across processes. Items and residual refer to the
longest worker. All arms pay for execution and verification.

```sh
build/d28-env/bin/python -m research.shards.large.static build/d29-local.json
python3 -m research.shards.large.static_report build/d29-local.json
python3 -m research.shards.large.static_report | diff - research/shards/large/STATIC_RESULTS.md
python3 -m unittest research.shards.test_sharding
```

## Interpretation

[Static cyclic placement](STATIC_RESULTS.md) reproduced the improvement
over full cyclic collection in all seven pairs. Routed hybrid won three
pairs against static and missed the threshold. The learned method
automatically found the same file split the static control reused.
This supports the value of the file split on this panel. It provides
no evidence of additional benefit from individual timing estimates
within the split. Static placement has an information advantage here
since the map came from D28.
