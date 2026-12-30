# D104–107 · dispatch uncertain files while workers are running

D103 lost every NetworkX target block despite shorter worker spread
under static learned placement in D99. Test whether leaving all
except three initial whole files and one optional stripe available
for live claims reduces this sensitivity. Keep the worker protocol
from D80–95, including file collection after claiming, full node
and phase checks and one pytest process per worker.

## Decision rule frozen before timing

Use summary i from the recorded source scout in D96–99 for block i.
For each file use protocol time T, count N and observed collection C
in microseconds. Model cost as T + 50N or T + min(C, 500N). Rank by
the largest fraction of total work under either model. For a shared
linear interpolation the normalized fraction is a weighted average
of the endpoint fractions. This makes the maximum an upper bound
within that family. It gives uncertain large files an early start.
It gives no bound on observed makespan under independent changes.

Compare keeping the leading file intact with cyclic striping across
three workers. In each scenario score both choices by the larger
of the average load including duplicate collection and the largest
indivisible piece, divided by original total work. Include the
second largest intact cost when scoring stripes. Use actual source
residue sums for stripe pieces. Minimize the worst normalized lower
bound, keeping ties intact. This is a relaxation, ignoring fixed
worker starts, protocol changes and claim order. Use only the 50N
endpoint in the single-model ablation.

## Evaluation

Run indexes, numerical, pooled and graph in that order using the
[D96–99 environments](LEARN.md). These are new timing blocks on
known cross-release transfers. Use seven shuffled target blocks
per panel, seeds from D96–99 plus 300, with individual hybrid
using three byte profiles, plain scout, single-model live and
two-model live. Charge file reading, planning, execution and
checks. Charge the full recorded source job from scratch for both
live models and all three calibration jobs plus the saved D96–99
write cost for hybrid. For two required jobs compare recorded
source plus target to plain source plus scout target, using the
original source pairs. Rebuild profile inputs before each block
outside timing. No designated failures. Audit the serial reference
against the committed release and replay all claims and assignments.

Require at least four of seven warm wins and 5% paired median
savings against hybrid, and no more than 2% paired median two-job
regression against scout on every panel. Report the ablation
separately. Keep scout as default unless the D100–103 two-job
threshold of 5% savings also holds throughout.

## Reproduce

Run on the target wheels with the committed source observations.
A new path starts a fresh experiment. An existing JSON path replays
that run. Omit the path for offline verification of committed data.

```sh
for spec in 'index series-2.3.3' 'numerical family-1.17.0' 'pooled series-2.3.3' 'graph nx-3.5'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.live "$1" "build/live-$1.json" || exit 1
done
python3 -m research.shards.large.live index | diff - research/shards/large/LIVE_INDEX.md
```

The hybrid row is labeled median to match the D96 archive. The
protocol vectors include fixture costs. Residual time includes
interpreter and plugin startup, collection and other work outside
measured phases and worker planning. The paired two-job estimates
reuse historical source jobs, as in D100–103. The independent serial
oracle and offline replay are validation costs outside job timing.
