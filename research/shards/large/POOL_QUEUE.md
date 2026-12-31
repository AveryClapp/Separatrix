# D179–180 · combine setup locality and live claims

D178's four-file signal group saved 6.56% over individual hybrid
but trailed the manual pair. The fastest uncalibrated method
had a 4.84 s median spread between worker processes. Preserve
the group while letting workers take remaining files on demand.

## Fixed design

Use the same 25 scikit-learn files and three workers on 1.8.0
to 1.9.0 first, then 1.7.2 to 1.8.0. These are fresh runs on
known workloads. Reuse the verified D49 and D40 source profiles
respectively. Recheck target serial IDs and phases, including
skips and expected failures. Keep global and per-ID seeds,
worker isolation and complete execution. Stop on disagreement.

Rank each file by its maximum share of total cost across three
historical profiles, with protocol time plus 50 µs per case.
The share over a common convex mixture lies between the extreme
observations because its weights are proportional to scenario
totals. This bound concerns the model only. For grouped queues
worker zero starts with every file containing n_jobs, in manifest
order. If no file matches or fewer than two would remain, use
ordinary ranking. Give workers one and two the next two highest
ranked files. All three claim remaining files after their private
work. No worker splits a file.

Shuffle seven blocks per panel with seeds 10179 and 10180.
Compare median hybrid, static bytes, manual pair, static signal,
ungrouped live, grouped live with largest bytes first (cold),
grouped live with the first profile (one), and grouped live with
all three profiles (queue). Use identical extraction for live
arms including the ungrouped control. Charge signal discovery,
profile serialization and reads, planning, collection and all
process costs. Calibration is charged only to scratch and uses
the required number of historical jobs. Serial oracles are for
verification only. No designated failures. Require at least four
wins and 5% paired median warm savings against hybrid and bytes,
plus four wins and 2% against each other control. Separately
test cold versus static bytes at four wins and 5% savings.

## Reproduction

Use the [D49](QUEUE_SKLEARN.md) and [D40](POOL.md) target
environments with their corresponding archived histories.
Keep installations immutable. Use fresh paths for measurement.
Omit the last path from each reporting command to replay its
archive. The offline audit reconstructs assignment and claim
order using the recorded byte sizes and mention counts. Source
code is needed to remeasure the signals.

```sh
for v in 1.9.0 1.8.0; do
  "build/sk-$v/bin/python" -m research.shards.large.pool_queue "$v" "build/pool-$v.json" || exit 1
  python3 -m research.shards.large.pool_queue_report "$v" "build/pool-$v.json" || exit 1
done
```

## D179 · target 1.9.0

[All 56 jobs](POOL_QUEUE_1.9.0.md) matched 3,851 verdicts. The
three-profile queue saved 11.36% over individual hybrid, 5.01%
over the manual pair and 7.45% over static signal. Its 0.50%
against ungrouped live placement and loss of 0.58% against one
profile leave no clear advantage for multiple profiles or for
grouping under live claims.

Cold grouping saved 7.80% against static bytes in seven wins,
meeting its criterion. Its median 8.29 s from scratch also beat
the calibrated queue's 34.66 s. This combines a changed ranking,
new claim mechanism and setup grouping. It does not isolate which
change was responsible. The new-file panel includes ungrouped
live bytes as an additional control.

## D180 · target 1.8.0

[All 56 jobs](POOL_QUEUE_1.8.0.md) matched 3,863 verdicts.
Queue saved 18.85% over hybrid but only 1.00% over the manual
pair. It lost to cold by 3.82% and one by 0.77%. The one and
three-profile rankings agreed exactly on this release. Different
claim timing can still change work distribution. The queue
criterion missed on both releases.

Cold saved 17.07% against static bytes, with all seven paired
savings positive again. The cold criterion held across both
releases. This finding applies to repeated runs of the same
25-file manifest, including 710 IDs new to the 1.8.0 run.
