# D75 · keep a registration dependency on one worker

The D73R pooled reference includes a decimal case generated when an
earlier module registers an extension type. All six file routes in
that archive put the registering file and its consumer on different
workers. D73R imported the registration everywhere. Freeze a targeted
alternative before measuring. Treat the two files as one unit and
apply lpt_one, ordering units by decreasing summed protocol cost
plus 50 µs per item. Preserve first occurrence ties and original
manifest order within each worker. Use the upstream import that occurs
during normal collection. No test or verdict may disappear.

First check collection alone on the worker owning the consumer in
lpt_one without the registration import. Require exactly the predicted
missing decimal case and no other difference. Never execute that
incomplete route. Then use the D73R independent references and
full execution checks. Compare individual hybrid, lpt_one and robust
with D73R registration against bound (one unit, natural registration).
Keep three workers, seven blocks shuffled in that order with seed
2100, D73R release pins and accounting. Charge calibration like
D73R and one job per suite for bound. Report the diagnostic collection
time separately. Require all verdicts and at least four wins with
5% lower paired median warm wall against both registered file routes
to favor bound. The dependency was identified on this panel, so this
tests a known constraint and cannot establish automatic discovery.

## Result

[The collection probe](COMBINED_REGISTRY.md) took 724 ms and found
15,861 of 15,862 expected cases on the consumer worker. Only the
decimal case was missing. All 28 complete runs preserved all 32,839
cases and their phase outcomes.

Keeping the files together had the lowest warm median (10.516 s)
and beat individual hybrid (12.375 s) in all seven blocks.
Its paired ratios against registered one-profile LPT and robust
were 1.007× and 1.017× respectively. Both fell short of the 5% gate.
The earlier small advantage of robust over one-profile LPT in
[D73R](COMBINED_LARGE.md) also reversed on median wall here.

Bound cost 22.650 s from scratch including one calibration per suite
and history loading. That assumes a known dependency. Discovering
the dependency would add cost. Placement and import behavior both
changed, so these timings cannot isolate the cost of the extra imports.

## Reproduction

Use the [D73R environment](SLOPE.md) and a fresh output path.
The final command verifies the archived run offline.

```sh
build/series-2.3.3/bin/python -m research.shards.large.combined registry build/registry-local.json
python3 -m research.shards.large.combined_report registry build/registry-local.json
python3 -m research.shards.large.combined_report registry | diff - research/shards/large/COMBINED_REGISTRY.md
```
