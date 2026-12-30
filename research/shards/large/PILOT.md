# D84–86 · decide replication during collection

D79–81 required different policies for different files. Freeze one
cold policy that can see the actual expansion of a file before
deciding whether to replicate it. This is a research backend with
the same [pytest restrictions](STREAM.md) as file dispatch.

Use descending target bytes. Workers start on files zero, one and
two. Immediately after collecting file zero, its owner publishes
the item count N by atomic rename. The other workers finish their
first file before checking that count, waiting if necessary. If
the rule selects replication, all workers execute file zero using
ordinal modulo three, with workers one and two collecting it after
their first private file. Then pull the remaining files in byte
order. Never skip a test. Reconstruct the decision, collection order,
all claims, execution and exact phase outcomes against serial
references. Include publication, waiting, repeated collection,
fixture teardown and all other worker costs.

Use B total file bytes and a working interval of 32 to 128 bytes
per collected item for the suite. Under equal item costs, the
largest byte file exceeds a worker's fair share for every density
in the interval if 3 × 32 × N > B. Use this conservative test
(pilot) and an aggressive control testing 3 × 128 × N > B
(eager). This bounds the model only. Neither equal costs nor
the density interval is guaranteed. D80's observed expansion
informed these choices.

Use D79's pins, three workers, serial checks and charges. Shuffle
cyclic, individual hybrid, lpt_one, adaptive, stream_bytes,
stream_bytes_top, eager and pilot in seven blocks. D84 replays D80
(seed 2108), D85 replays D79 (2109), D86 pools D55 arrays followed
by D57 conversions for the first time (2110). The last panel tests
a new combination of previously measured suites. No designated
failures. Report paired warm ratios, scratch and first use, process
spread, collection, decisions and waiting. Favor pilot only if
within 5% of both fixed byte dispatch variants on paired median
wall on every panel and at least 5% faster than warm hybrid with
four wins on each. Keep negative results.

## D84 result

[All 56 jobs](COMBINED_PILOT_GIANT.md) preserved 29,934 tests.
Both policies replicated the 12,871-item file. Median maximum
helper wait was 0.22 ms. Pilot beat warm hybrid in all seven
blocks at 1.145× and intact byte dispatch at 1.266×. Its ratio
to unconditional striping was 1.004× with five wins. Adaptive
width won warm in every block but needed 12.14 s of calibration.
Pilot had the lowest standalone scratch median at 7.619 s.
