# D24 · SciPy backend labels

Exploratory follow-up on the same release pair after D23 revealed heavy
ID churn. Reuse the three archived SciPy source profiles and serial target
verdict oracle. Use fresh target jobs, preserving D23 timing and checks.

Compare exact-name hybrid to hybrid and protocol-aware scenario scheduling
with a restricted fallback. Reserve exact matches first. For unmatched
IDs, remove one leading NumPy backend parameter from the final pytest
parameter list, preserving file, class, function and remaining parameters.
Transfer timing only if exactly one unmatched target proposes the source
and it exists and is unused. Keep the same per-profile median fallback for
everything else. Never change execution IDs or use aliases for verdicts.

Seven randomized blocks with seed 2049. Report paired wall ratios, ranges
and wins for matched hybrid versus original and matched scenario versus
both hybrids. Require at least four wins and 5% lower paired median wall
against matched hybrid to credit the scenario planner. This is a repeat
on a known target with a source-only timing model.

## Reproduction

Use the target environment specified in [D23](TRANSFER.md). The source
profiles and target verification reference come from the committed D23
archive. Run these commands from the root with an unused output path.

```sh
build/d23-new/bin/python -m research.shards.large.backend build/d24-local.json
python3 -m research.shards.large.backend_report build/d24-local.json
```

Hybrid uses exact names and median phase sums. Matched uses the same
planner and times with the backend fallback. Scenario uses that fallback,
whole source protocol durations and the D22 marginal energy rule.
Each method performs its own target collection, then three workers
independently collect and execute their assigned subsets. Timing includes
the mapping operation. The serial target verdict reference is experimental
overhead shared with D23 and excluded from job wall. No timing from the
target is used for training.

## Outcome

The [results](MATCHED.md) support better timing transfer on this release
pair. Matched hybrid won all seven pairs against exact-name hybrid.
Once both methods had those matches, scenario won only three pairs and
failed the switch threshold. Backend aliases are predictions of cost,
never proof of semantic equivalence. The rule was motivated by this
target and remains scoped to the experiment pending independent replication.

```sh
python3 -m research.shards.large.backend_report | diff - research/shards/large/MATCHED.md
python3 -m unittest research.shards.test_sharding
```
