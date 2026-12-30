# D31 · measure heterogeneous item overhead

Exploratory repeat on the D30 pandas panel. Freeze before collecting
new target jobs. Reuse the original three source observations and
serial verification reference. Use protocol durations directly in
place of phase sums plus the constant dispatch charge. Retain the
50 microsecond collection model, beam width and all D30 checks.
Use protocol durations for placement inside each file as well.

Compare full cyclic, original D30 beam, full hybrid with median
protocol times and beam with protocol vectors. Use seed 2056 and
seven new randomized blocks. Count all costs as in D30. Report
paired warm wall ratios, ranges and wins. Require four wins and
at least 5% lower median paired wall over each control to favor
protocol beam. This repeats a known target after inspecting a loss.
It is not independent evidence of generalization.

## Reproduction

Use the [D30](GROUPBY.md) target environment. The first two commands
replay live jobs and report the new observations. The other commands
verify the archived results offline. Use an unused output path.

```sh
build/pd-new/bin/python -m research.shards.large.overhead build/d31-local.json
python3 -m research.shards.large.overhead_report build/d31-local.json
python3 -m research.shards.large.overhead_report | diff - research/shards/large/PROTOCOL_RESULTS.md
python3 -m unittest research.shards.test_sharding
```

The median arm applies hybrid placement to full protocol durations.
Beam uses D30 phase sums plus a constant dispatch charge. Protocol beam
uses observed source protocol durations for both file routes and
within-file scenario placement. All worker item and residual columns
still use reported target phases so they remain comparable across arms.
Protocol timing covers pytest work between entering and leaving the
item hook. That includes reporting, fixture orchestration and plugin
work outside the phase timers. Its attribution to an individual item
can depend on ordering and neighboring items.

## Interpretation

[Protocol beam](PROTOCOL_RESULTS.md) won all seven warm pairs against
each control. Its paired median speedup was 1.186× against the original
beam, 1.037× against full protocol hybrid and 1.029× against cyclic.
The two strongest comparisons missed the 5% decision threshold. Cyclic
also remained the clear cold winner. The protocol model left categorical
tests on one worker and moved its other files elsewhere. The observed
gain includes both changed placement and timing inputs. The repeats
share an already observed target, and no default was changed.
