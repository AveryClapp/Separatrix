# D182 · isolate cold grouping on the D179 manifest

Cold grouping beat static bytes in seven of seven D179 blocks.
Test whether grouping adds value to live claims on the same
files. Use fresh measurements after the D181 run. This is a
replication and ablation on a selected workload.

Keep the D179 1.9.0 serial reference, seeds for individual tests,
three workers, phase verification and file claim checks. Shuffle
static bytes, ungrouped live bytes and D179 cold grouping in
seven blocks with seed 10182. All use zero profiles. Ungrouped
live bytes uses only size metadata. Charge the signal read and
all other routing and process costs. Retain all outcomes.
Require four wins and 5% paired median completion savings against
static bytes and four wins and 2% against ungrouped live bytes
to recommend grouping. No designated failures.

## Reproduction

Use [D49's installed target](QUEUE_SKLEARN.md). The first
command revalidates the serial reference and runs the seven
blocks. Supply an unused path. The second replays the archive.

```sh
build/sk-1.9.0/bin/python -m research.shards.large.cold_queue build/d182.json
python3 -m research.shards.large.cold_queue
```

The D49 ledger provides the independent reference and identifies
new cases for analysis. No historical profiles enter placement.
The offline audit reconstructs file assignments, claim order,
coverage and timing. Remeasuring sizes and signals requires the
target wheel.

## Result

[All 21 jobs](COLD_QUEUE_RESULTS.md) reproduced 3,851 cases.
Grouped live scheduling saved 11.44% versus static bytes in
six wins. Ungrouped live scheduling also won six, saving 9.12%.
The direct paired comparison had grouping 1.82% slower in the
median, with three wins. Separate arm medians differed by only
4 ms. Retain the simpler ungrouped queue as the cold control.

The host clock advanced roughly 29 minutes during a roughly
three-minute polling interval. The stored monotonic job durations
range from 8.43 to 13.03 s. The last block has both live arms'
longest observed durations, including a 45.70% regression for
grouping against static bytes. Keep every block. The clock
discontinuity limits interpretation of the timing spread.
