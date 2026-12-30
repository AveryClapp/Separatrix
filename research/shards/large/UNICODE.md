# D156 · isolate a recurring pandas uniqueness failure

D144 and D154 stopped on two variants of the same upstream test.
Before further scheduling claims on this panel, check whether
the discrepancy also occurs with a small, stable collection.

Run 14 fresh paired blocks on pandas 2.3.2 and 2.3.3 with the
D147 interpreters, hash seed zero, one numerical library thread
and upstream pandas options. In each block shuffle the four
release and scope combinations using seed 10156. Run either
the exact upstream function with both parameters or its entire
test file via ordinary serial pytest. Leave normal XML output
and all upstream fixtures enabled. Use only the D22 observation
plugin. Neither live claims nor reporter fusion is active.

Compare every ID and phase to the corresponding D147 reference.
Preserve unexpected verdicts as observations in this diagnostic.
Require the expected population and both focal node IDs. Record
per-process wall and each disagreement. Treat collection or
infrastructure errors as incomplete evidence. No timing comparison
or independence assumption across repetitions. Failure to
reproduce here cannot certify the full panel or distinguish
worker order, memory layout, process state and concurrency.

## Reproduction and results

Use the D147 series-2.3.2 and series-2.3.3 environments.
The archived data stores phase triples in reference order.
The runner checks each collected and executed ID in order
against the same mixed references used by D147.

```sh
python3 -m research.shards.large.unicode_study build/serial-unique.json
python3 -m research.shards.large.unicode_study | diff - research/shards/large/UNICODE_RESULTS.md
```

[All 56 processes](UNICODE_RESULTS.md) agreed with the reference.
Each release ran 14 isolated two-case jobs and 14 whole-file
448-case jobs. Across both versions, 112 focal executions and
12,600 executions including other cases matched. The failure
remains unresolved. These controls lack the longer worker history,
per-item seed hook and concurrent execution of the mixed panel.
Do not treat an isolated pass as grounds for overriding a suite
failure. The next useful observation is a failing worker's exact
file prefix and phase sequence, which the earlier stops did not
retain.
