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

## D85 result

[All 56 jobs](COMBINED_PILOT_WINDOW.md) preserved 22,078 cases.
Neither rule replicated the 978-item file. Pilot beat warm hybrid
in seven blocks at 1.185× and remained within 2% of both fixed
dispatch variants on paired median wall. Intact byte dispatch was
fastest cold at 5.384 s, followed by eager at 5.391 s and pilot at
5.407 s. One-profile LPT was fastest warm at 5.315 s.

## D87 transfer protocol

Before reading D86 results, freeze a cross-project replay of the
same eight methods and thresholds on [D81's SciPy panel](STREAM.md)
with the D81 environments and references, seed 2111. This tests
whether one rule can transfer to a suite with a different overhead
profile. The SciPy manifests were already studied. Keep this result
separate from the original three-panel criterion.

## D86 result

[All 56 jobs](COMBINED_PILOT_ARRAY.md) preserved 16,507 cases.
The first file again contained 978 items and neither policy
replicated it. Pilot beat warm hybrid 7/7 at 1.229×. Both fixed
dispatch variants were within 2% of pilot on paired wall.
Warm adaptive and one-profile LPT beat pilot in all blocks.

The original three-panel criterion passed. On D84, pilot was
faster than both fixed alternatives on paired median wall. On
D85 and D86 its largest paired slowdown against either was about
1%. All three panels produced identical decisions for eager and
pilot. They do not distinguish the value of the thresholds.

## D88 · separate the thresholds

After inspecting archived file sizes, select arithmetic followed
by conversions to separate the rules. The known 12,871-item file
remains largest by bytes. With 1,268,515 total bytes the conservative
rule should leave it intact and eager should replicate it. This is
a deliberately selected stress case. It changes the rest of the
workload, so it cannot isolate the effect of adding irrelevant bytes.

Use D84 pins, checks, costs and three workers. Before measuring
the new combination freeze seven blocks shuffling median hybrid,
adaptive, eager and pilot with seed 2112. Require at least four
wins and 5% lower paired median wall to favor either threshold over
the other on this panel. Report warm and scratch comparisons, worker
spread and collection. No failures are designated.

## D87 result

[All 56 SciPy jobs](COMBINED_PILOT_SCIPY.md) preserved 4,283
cases. The largest file by bytes contained only 133 items.
Neither policy replicated it. Pilot beat hybrid 7/7 at 1.093×
and stayed within 5% of both fixed dispatch policies. However,
it lost six blocks to intact byte dispatch. Median maximum helper
wait was 353 ms, compared with less than 1 ms on all three pandas
panels. The barrier can idle workers when a large module takes
a long time to collect but generates few items. The warm wall
gap between standalone medians was 86 ms, so the longest wait
does not directly measure the potential wall saving.
