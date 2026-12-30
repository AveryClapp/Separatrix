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

## D104–107 results

All 112 target runs matched the serial references. Positive values
mean less time for the two-model policy. Each cell is the median of
seven paired percentages.

| Panel | Warm vs hybrid | Warm vs scout | Warm vs single | Two jobs vs scout |
|:--|--:|--:|--:|--:|
| [pandas indexes](LIVE_INDEX.md) | 18.05% | −1.15% | −0.98% | −0.65% |
| [SciPy numerical](LIVE_NUMERICAL.md) | 14.78% | 8.91% | −1.32% | 6.77% |
| [pandas pooled](LIVE_POOLED.md) | 20.17% | −0.46% | 0.32% | −0.72% |
| [NetworkX](LIVE_GRAPH.md) | 31.18% | 0.63% | −1.03% | 0.83% |

All panels passed the hybrid and 2% regression screen. Only SciPy
cleared the stronger 5% two-job threshold. There, median worker
spread fell from 314 to 13 ms. Live claims also avoided the size
of the D103 loss on NetworkX. These comparisons cannot attribute
the gain to the second collection model. It changed 25 of 28 plans
but won only nine warm comparisons against single. Both policies
striped only on pooled pandas. On that panel spread fell from
341 to 64 ms relative to scout, while aggregate process time rose
by 453 ms. The largest workload still needs less total work.

## D108 · larger mixed panel

Freeze a larger transfer before collecting timings. Combine pooled
pandas and indexes in that order, then add all 26 test modules under
tests/{apply,base,construction,generic,reductions} in path order.
The initial manifest proposed dtypes and strings. The uniqueness
check caught all 26 were already in the combined manifest, so this
substitution precedes collection. These five suites are new here. Reuse the D104–107 decisions and
criteria unchanged. Run fresh source and target serial references,
three new byte profiles and seven new source pairs using D96's
protocol. Use seed 2122 plus 100 on source and plus 300 on target.
Verify previously measured cases against D96 and D98 and use the
independent serial run as the reference for the additional suites.
Measure writing the hybrid input here. Keep live scout as the
control even if the candidate beats hybrid. Use pandas 2.3.2 → 2.3.3
in the same environments as D104 and D106.

Run the source and independent target reference in a new directory.
The live command runs a second serial target check and the 28
target jobs. The archived result also contains source profiles,
paired telemetry and the independent references.

```sh
for v in 2.3.2 2.3.3; do
  "build/series-$v/bin/python" -m research.shards.large.mixed build/mixed-local || exit 1
done
build/series-2.3.3/bin/python -m research.shards.large.live mixed build/mixed-local/live.json
python3 -m research.shards.large.live mixed | diff - research/shards/large/LIVE_MIXED.md
```

### D108R empty modules

The first 51,741-case serial source ran, then assignment stopped
on test_numba.py before a source profile finished. The pinned
environments lack Numba and xarray. Both releases collect zero
items from tests/apply/test_numba.py and tests/generic/test_to_xarray.py
due to module-level import skips. Preflight the full 157 files
and require identical ordered IDs from the remaining 155 before
saving either reference. Collection found 51,741 source and 51,911
target cases. Keep the environments and every collected test.

### D108R result

[All 28 target jobs](LIVE_MIXED.md) preserved 51,911 verdicts,
including 4,793 cases from the additional suites. Robust beat
individual hybrid in all seven blocks with 24.10% paired median
savings. Worker spread fell from 1.923 s to 0.100 s. Summed process
time also fell from 42.14 s to 34.70 s.

Against single, the paired median saving was only 0.04%. The
two-job gain over scout was 0.68% with five wins. A single job
from scratch still favors scout at 11.90 s versus 23.48 s including
the recorded source job. The live strategy passed the screening
criterion and missed the stronger rollout threshold.
