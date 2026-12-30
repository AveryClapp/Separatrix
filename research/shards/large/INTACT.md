# D35 · is splitting small files worth the cost?

Exploratory repeat on D34. The three most expensive source files were
placed intact but many small files were replicated. Test whether simpler
whole-file placement is enough. Reuse the same serial verification and
earlier release history. Keep every D34 verdict check. No changes to
the upstream suites.

Seven blocks with seed 2060, comparing byte placement, median beam,
whole-file LPT on the median of three per-file protocol sums, and a
whole-file variant of minimax beam. For both whole-file methods add
50 microseconds per collected source item to each file time. Constrain
the latter search to single-worker masks, keeping three observations
and D30 pruning. Charge routing, setup, execution and verification in
job wall. Report history costs separately, with cold and warm wall.
Measure paired ratios, ranges and wins. Require at least four wins and
at least 5% lower median paired warm wall versus every alternative to
recommend the constrained minimax variant. This is a known panel.

## Reproduction

Use the [D32R target environment](SERIES.md) and an unused output file.
The source timing history and target verification reference come from
D34. The first-use estimate conservatively includes loading the full D34
archive and reconstructing all three vectors. Scratch adds all three
source jobs. File sizes are measured live in every byte-control arm.
The two whole-file timing methods transmit file lists only.

```sh
build/series-2.3.3/bin/python -m research.shards.large.intact build/intact-local.json
python3 -m research.shards.large.intact_report build/intact-local.json
python3 -m research.shards.large.intact_report | diff - research/shards/large/INTACT_RESULTS.md
python3 -m unittest research.shards.test_sharding
```

## Interpretation

[Whole-file LPT](INTACT_RESULTS.md) was fastest by median warm wall.
It beat the item-median beam in all seven pairs, with a 1.036× median
paired ratio, and avoided 1,175 duplicate collection entries. It also
beat the size rule in every warm pair. Constrained minimax won only
two pairs against LPT and missed the threshold. Byte placement remains
the cheapest from scratch. This ablation uses the same workload that
motivated the hypothesis. It needs independent replication.
