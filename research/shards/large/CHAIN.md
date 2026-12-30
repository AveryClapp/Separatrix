# D100–103 · do two useful jobs pay for recording?

D96–99 hold the first recorded profile fixed for seven target
blocks. That isolates target variability but leaves sensitivity
to a particular source schedule unresolved. Before examining the
D98 or D99 transfer results, freeze a separate paired analysis.

For each source pair i from D96–99, reconstruct the exact summary
of recorded scout i. That job already paid to construct and write
the summary. Rerun the target in a new shuffled block i of plain
scout, fixed and learned. Use only summary i in that block. Time
reading it independently for both consuming methods. Recreate each
file from evidence before the block, outside timing. Require a fresh
target reference matching the original, full claim and phase checks,
and exact verification of the newly reconstructed routes. Keep
the same environments and three workers. Use the D96–99 seeds plus
200. Do not combine timings from different panels.

Compare the sum of two required jobs, first the original plain
source plus fresh plain target, then the original recorded source
plus fresh target including the profile read. These costs are
paired sums from sequential studies, not live consecutive commits.
The seven source pairs are reused from the earlier experiments.
Report paired median savings, ratios, ranges, wins, target-only
effects and variation in routes. Require at least four paired wins
and at least 5% lower paired median total wall versus plain scout
on each panel to favor learned for a two-job rollout. Compare
against fixed separately. Report failures of this criterion.

## Reproduce

Use the target environments in [D96–99](LEARN.md) and the
committed source observations. Use new paths to measure fresh
jobs. An existing file is read and verified without rerunning.

```sh
for spec in 'index series-2.3.3' 'numerical family-1.17.0' 'pooled series-2.3.3' 'graph nx-3.5'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.chain "$1" "build/chain-$1.json" || exit 1
done
python3 -m research.shards.large.chain index | diff - research/shards/large/CHAIN_INDEX.md
```

Compute the percentage saved within each pair as the difference
in total time divided by plain scout total time. Take the median
of these percentages. Each panel has seven pairs, so a majority
of wins follows automatically from a 5% median saving.

## Results

All 84 new three-worker jobs matched the fresh serial references.
No panel cleared the two-job criterion. The first two estimates
were positive in every pair, but fell short of the required size.

| Panel | Learned routes | Two-job wins vs scout | Paired median time saved | Wins vs fixed |
|:--|--:|--:|--:|--:|
| [pandas indexes](CHAIN_INDEX.md) | 7 | 7/7 | 2.42% | 2/7 |
| [SciPy numerical](CHAIN_NUMERICAL.md) | 6 | 7/7 | 3.86% | 5/7 |
| [pandas pooled](CHAIN_POOLED.md) | 7 | 4/7 | 0.15% | 5/7 |
| [NetworkX](CHAIN_GRAPH.md) | 7 | 0/7 | −3.24% | 1/7 |

On the largest panel, the median paired saving fell from 151 ms
on the target to 25 ms over two jobs. On NetworkX, all seven
learned maps differed and all seven lost to live dispatch on the
target. The loss persisted when changing the source observation.
The largest median profile read was 0.121 ms, far below the 222 ms
median target deficit on NetworkX. Keep live dispatch as the
two-job control. A follow-up should test which files to leave for
live assignment when observed collection is unstable. These panels
contain no designated regressions for time-to-failure analysis.
