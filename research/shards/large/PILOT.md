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

## D88 result and correction

The premeasurement prediction about the largest file was wrong.
I checked which file was largest within each panel and summed the
panel bytes, but failed to compare the two maxima. In the pooled
manifest test_to_datetime.py was largest at 147,496 bytes and
generated 978 cases. The 12,871-item test_datetime64.py ranked
second at 90,255 bytes. Both rules left every file intact.
This experiment cannot resolve which threshold to use. The
[28 original comparisons](COMBINED_PILOT_STRESS.md) remain
unchanged and all preserved 34,671 cases.

Pilot beat warm hybrid in seven blocks at 1.041×, below the
earlier 5% target. Its median worker spread was 3.703 s versus
433 ms for warm adaptive, which replicated the arithmetic file
on two workers. Adaptive finished in 8.076 s versus pilot's
10.047 s but needed 20.101 s from scratch. The next question is
whether observing all three initial files can identify the giant
without adding a costly barrier on suites like D87.

## Reproduction

Use the [D79–81 environments](STREAM.md#reproduction). Each
measurement needs a fresh path. The final command in the loop
replays the committed evidence offline.

```sh
for study in pilot_giant pilot_window pilot_array pilot_scipy pilot_stress; do
  python=build/series-2.3.3/bin/python
  if [ "$study" = pilot_scipy ]; then python=build/family-1.17.0/bin/python; fi
  "$python" -m research.shards.large.combined "$study" "build/$study-local.json" || exit 1
  python3 -m research.shards.large.combined_report "$study" "build/$study-local.json" || exit 1
  name=$(printf '%s' "$study" | tr '[:lower:]' '[:upper:]')
  python3 -m research.shards.large.combined_report "$study" | diff - "research/shards/large/COMBINED_$name.md" || exit 1
done
```
