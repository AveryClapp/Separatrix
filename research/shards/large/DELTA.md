# D70 · price a file swap without rebuilding its map

D69 measured 222 ms of preparation for refine. Before benchmarking,
replace full scoring of intact neighbors with a two-worker update.
With a fixed total in each endpoint, moving a file changes only
its source and destination loads. A swap is a move of their cost
difference. Precompute three worker excesses at both endpoints
and take the maximum of six updated values for each neighbor.
Keep all tie orders and the same four-step bound. This changes
intact search from cubic to quadratic time per step in the file
count and avoids materializing the neighborhood.

Measure full refine planning, including queue comparisons, against
the D69 implementation using the first prior execution from each
of D66R and D67 and their union, and D55 and D56 and their union.
Require exact route equality throughout. Shuffle the two implementations
within eleven paired blocks per panel using seed 2095 after one
untimed validation each. Report median milliseconds, paired ratios,
ranges and wins. Favor the new implementation if the maps agree,
it wins six blocks and reduces paired median planning time at least
20% on each union. Time planner calls on this host with histories
already loaded. No execution or end-to-end speedup is measured.

## Results

[Both implementations](DELTA_RESULTS.md) chose identical routes on
all six inputs. Delta won 66 of 66 planning comparisons. The paired
median speedup was 7.549× on 43 SciPy files and 12.877× on 82 pandas
files. Pandas median planning fell from 174.415 ms to 13.529 ms.
On 20 window files with 10,712 items the improvement was only 1.113×.
The union criterion passed. Use delta in refine and local. These
are research policies and do not change the production CLI.

Use CPython 3.12.16 from the D32R environment and a new timing path.
The second command checks the published archive with both planners.

```sh
build/series-2.3.3/bin/python -m research.shards.large.delta build/delta-local.json
python3 -m research.shards.large.delta | diff - research/shards/large/DELTA_RESULTS.md
```

## D71 · wall time replay

Freeze before timing. Use D69's known pandas union, same independent
reference and phase checks, fixed three workers, same historical inputs
and calibration charges. Run combined one-profile whole-file LPT,
original refine and delta refine, shuffled in that order for seven
blocks with seed 2096. Verify identical refine file routes. Keep queue
execution live so claims may differ. Charge placement and verification.
Compare full wall, preparation and process costs. Require four wins
and 2% lower paired median warm wall against original to claim a
measurable end-to-end gain here. Compare with LPT separately and
retain losses. This is a diagnostic on known data.

## D71 result

[All 21 jobs](COMBINED_DELTA.md) preserved 15,853 cases. The two
refine implementations chose identical routes throughout. Median
preparation fell from 193.62 to 18.34 ms. Delta beat original in
all seven blocks at a paired median 1.075× for full warm wall,
meeting the criterion. Median worker process sums differed too,
so the wall difference cannot all be attributed to faster planning.

One-profile LPT remained faster at 4.523 s versus 4.683 s for delta.
Delta won only three blocks against LPT. Both paid 6.190 s of prior
execution and 107 ms of archive loading from scratch. This change
improves refine on the replay without establishing a reason to
prefer it over LPT.

The D66–69 commands keep their original scoring implementation
for reproducibility. D71 runs both on the same inputs.

```sh
build/series-2.3.3/bin/python -m research.shards.large.combined delta build/delta-execution.json
python3 -m research.shards.large.combined_report delta build/delta-execution.json
python3 -m research.shards.large.combined_report delta | diff - research/shards/large/COMBINED_DELTA.md
```
