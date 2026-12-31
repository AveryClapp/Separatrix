# Setup-aware test sharding

Use the [planner](../../separatrix/sharding.py) to assign all tasks to workers.
It emits zero-based indices in original order within each worker. Execute one
process per suite per worker, combining its assigned tasks. Check that tests
are independent across workers before enabling sharding. The repository CI
checks archived evidence only.

```sh
echo '{"workers":2,"setup":{"api":80,"cli":50},"tasks":[["api",8],["cli",7],["api",6],["cli",5],["api",4]]}' > manifest.json
python3 -m separatrix.sharding manifest.json
python3 -m separatrix.sharding manifest.json --policy exact --limit 100000
```

Supply nonnegative integer times in one unit. Each task is a suite name and
the time for one test or group. Estimate setup from process overhead,
including collection, once per active suite on each worker. The CLI defaults
to hybrid. It splits suites exceeding the average load, places their longest
tasks first accounting for setup, then places remaining suites intact.
For research reproducibility the Python function `schedule` defaults to
exact search. Pass `policy="hybrid"` for the CLI behavior.

## Scheduling results

**Keep hybrid as the default.** Giving idle workers the next file
worked well when several files shared the load. On two suites, one
expensive file kept the last worker busy after the others finished.

The table compares the same experimental queue with individual-test
hybrid. The queue ranks whole files using three earlier timing profiles
and current file sizes. Each row uses seven shuffled comparisons on
three local workers. Positive savings mean the queue finished sooner.
Warm time includes reading the profile, planning, process startup and
test execution. Scratch also charges for building the profile.

| Workload | Tests | Warm savings | Scratch savings | Warm wins |
|:--|--:|--:|--:|--:|
| [scikit-learn combined](large/FRONTIER_UNION.md) | 4,069 | 10.41% | 2.82% | 7/7 |
| [NetworkX](large/FRONTIER_GRAPH.md) | 2,244 | 30.17% | 9.35% | 7/7 |
| [SciPy integration and interpolation](large/FRONTIER_NUMERICAL.md) | 1,531 | 11.54% | 2.59% | 7/7 |
| [pandas pooled](large/FRONTIER_POOLED.md) | 34,671 | −5.08% | −1.03% | 0/7 |
| [scikit-learn parallel setup](large/FRONTIER_FANOUT.md) | 218 | 12.41% | 3.80% | 7/7 |
| [SciPy optimization holdout](large/FRONTIER_OPTIMIZE.md) | 1,301 | −22.27% | −3.31% | 1/7 |

Savings are medians of paired percentages. The scikit-learn panels
overlap. A simpler queue ordered by file size beat the experimental
queue from scratch in every block across these six panels.

### What changed when we split one file?

The [pandas follow-up](large/PEAK_WIDTH.md) used a fresh set of
blocks. One file contained 12,871 tests. The model chose two workers
for that file and beat hybrid by 16.99% warm and 3.86% from scratch.
A fixed three-way split beat the model in six of seven blocks.

| Policy | Median warm time | Median gap between first and last worker |
|:--|--:|--:|
| Individual hybrid | 10.96 s | 794 ms |
| Whole files by peak historical share | 10.14 s | 3,743 ms |
| Adaptive split across two workers | 8.87 s | 134 ms |
| Fixed split across three workers | **8.40 s** | **65 ms** |

### How quickly did a failure reach the coordinator?

In the [pandas Index regression](large/FRONTIER_INDEX.md), prioritizing
fixtures associated with the changed dependency and ordering by file
size delivered the first failed call in a median **745 ms**, compared
with **1,499 ms** for hybrid. Each job continued through all 12,447
verdicts, including 18 failed calls and two setup errors.

[Study design and reproduction](large/FRONTIER.md) ·
[Width selection and limitations](large/PEAK_WIDTH.md)

## Model and limits

The objective is maximum predicted worker load. Lower bounds are the
average cost counting each setup once, rounded up, and the largest task
with its setup. Branch and bound adds unavoidable repeated setups as
assignments become fixed and skips equivalent workers. Above 200 tasks
it uses heuristic candidates only. Check `optimal` and `lower_bound` after
any bounded search. Optimality applies to the supplied estimates.

For ordered items, `balanced_ends(costs, k)` returns exclusive ends of k
nonempty contiguous groups. For any proposed cap, taking the longest
feasible prefix reaches at least as far as any other first cut. Induction
gives the fewest groups under the cap. Splitting groups preserves feasibility
for nonnegative times, so binary search finds the smallest feasible cap.
This optimizes the largest group before placement.

## Evidence

Three local workers ran component suites from Humanize, Click, attrs and
Packaging, joined by more-itertools from D18 onward. Each arm ran the same
eligible tests, excluding xfail and Hypothesis cases. The replay checks
collection, phase outcomes, module paths and failure identities. Times cover
planning through process completion. Calibration on parent revisions is
separate and would need to be reused. No hosted provider was measured.

* [D17](PROTOCOL.md) and [D18](TRANSFER.md) [measurements](TABLES.md)
  show that avoiding repeated starts helped short suites. Whole-suite
  placement tied the exact plan in D17. D18's hybrid was competitive.
* [D19](GRANULARITY.md) [results](SEGMENTS.md) favor duration-balanced
  cuts over equal counts with the same solver in all seven pairs. Both
  arms used the same 7.70 seconds of prior profiling.
* [D20](CONTROL.md) [results](PLACEMENT.md) separate placement from cuts.
  Balanced denotes exact placement, hybrid uses identical cuts, and
  individual uses hybrid with one task per more-itertools test. Exact
  placement lost five pairs against hybrid and six against individual.
  It failed the predeclared threshold against both. Test time variability
  and planning cost can overwhelm small modeled improvements.

These repeated jobs share projects. They measure full wall time, with
historical failures in D17 only. They cannot establish time to first failure,
cross-project generalization, or a provider ranking.

## Reproduce from the repository root

Offline checks require only Python's standard library.

```sh
python3 -m unittest research.shards.test_sharding
python3 -m research.shards.report | diff - research/shards/TABLES.md
python3 -m research.shards.segments_report | diff - research/shards/SEGMENTS.md
python3 -m research.shards.segments_report --control | diff - research/shards/PLACEMENT.md
```

Live replay downloads and executes upstream code. Use an isolated machine
without credentials, with Git and uv installed. Choose unused output paths.

```sh
uv venv --python 3.12.16 build/shard-env
P=build/shard-env/bin/python
uv pip install --python "$P" -r research/history/requirements.txt
"$P" -m research.history.prepare
"$P" -m research.shards.replay build/d17-local.json
"$P" -m research.shards.transfer build/d18-local.json
"$P" -m research.shards.granularity build/d19-local.json
"$P" -m research.shards.granularity build/d20-local.json --control
"$P" -m research.shards.report build/d17-local.json build/d18-local.json
"$P" -m research.shards.segments_report build/d19-local.json
"$P" -m research.shards.segments_report build/d20-local.json --control
```

## D21 · a historical failure in Tenacity

The [protocol](VARIABILITY.md) and [measurements](TENACITY.md) extend
individual placement to a previously unused repository. Median uses
three parent durations per item. New moves previously unseen IDs first
on their assigned worker. Envelope also replaces the median with the
maximum observed duration. All three use the same setup-aware hybrid.

The upper envelope failed the 5% threshold on both revisions. Running
the new test first reduced time to the first failed call in all seven
pairs. The only added test exercises the known regression, so this is
a favorable single case for new-first ordering. The timestamp records
pytest detection inside a worker. The benchmark collects its output
after the process exits. Every job completed all 142 tests.

The 5.63 s parent calibration dominates a cold run. Collecting the
target IDs also costs about 0.10 s per job. Costs exclude downloading
and preparing source trees. No production test order was changed.

Recompute offline with the first command. Run the other two in the same
isolated Python environment described above to repeat the live experiment.

```sh
python3 -m research.shards.variability_report | diff - research/shards/TENACITY.md
"$P" -m research.shards.variability build/d21-local.json
"$P" -m research.shards.variability_report build/d21-local.json
```

## D22 · larger numerical suites

The [multi-scenario experiment](large/README.md) used 15,493 NumPy and
12,706 SciPy items and three local workers. [Paired timings](large/RESULTS.md)
show a small gain on SciPy and a near tie on NumPy. The scenario planner
won six and four of seven pairs respectively. Neither paired median
cleared the 5% requirement. Keep the hybrid CLI default. NumPy's ratio
of separate wall medians favors hybrid while its median paired ratio
barely favors the scenario planner. Those statistics answer different
questions. Both methods use the same parent-free, same-release profiles.

## D23–D24 · transferring timing history across releases

[Release transfer](large/TRANSFER.md) exposed a problem with matching
pytest names across versions. SciPy 1.16.0 added a backend label to
thousands of cases. In the [follow-up](large/BACKEND.md), accounting for
that label raised timing matches from 148 to 12,408 of 12,654 items.
[Matched hybrid](large/MATCHED.md) reduced median warm wall from 6.01 s
to 5.39 s and won all seven pairs. Scenario scheduling tied matched
hybrid. The gain came from reusing better timing estimates on this
specific release pair. The experiment never used aliases to skip tests.

## D25R · planning during collection

On [SciPy FFT](large/INLINE.md), computing the same assignment inside
each pytest worker removed a redundant serial collection and gave a
[1.313× paired warm speedup](large/FFT.md) in seven local pairs.
The first unseeded experiment was rejected after a numerical failure.
The repeat fixed NumPy's legacy random stream per test ID. The
uncertainty-aware policy did not beat matched hybrid on this panel.

## D26 · testing the cost of timing history

On [SciPy ndimage](large/NDIMAGE.md), moving a backend parameter restored
timing matches for 4,718 additional items. The [paired measurements](large/CYCLIC.md)
showed only 1.3% median speedup for scenario scheduling over unprofiled
round-robin assignment. The scenario method lost four of seven pairs
to hybrid with the same timing lookup. Dedicated calibration cost 6.49 s,
over four times the median unprofiled job.

## D27 · learning from completed jobs

[Reusing timing records](large/REUSE.md) from three completed D26 jobs
required 13.33 ms to load and reassemble locally. On the next patch
release [scenario scheduling](large/HISTORY.md) won six of seven pairs
against median hybrid, with only a 0.6% median paired speedup. Keep the
current default. These figures assume a shared local filesystem.

## D28 · routing files before collection

[File routing](large/ROUTE.md) on SciPy 1.16.2 avoided 7,790 duplicate
collection entries. [Routed hybrid](large/ROUTING.md) was 1.073× faster
in paired median warm wall against both full-collection hybrid and cyclic,
winning all seven pairs against each. Scenario placement within the
same route added little. Cyclic retained its advantage from scratch.

## D29 · fixing the file map

A [static map](large/STATIC.md) copied from D28 with round-robin
assignment within each file [matched routed hybrid](large/STATIC_RESULTS.md).
Both beat full cyclic collection in all seven pairs on the same panel.
The known split accounts for the observed gain within measurement noise.

## D30–D31 · pandas groupby transfer

The [bounded file planner](large/GROUPBY.md) lost every initial pair
on 11,084 pandas items. Inspection showed substantial pytest overhead
outside phase timers on skipped or expected-failure cases. Using
[whole protocol observations](large/PROTOCOL_COST.md) on the same
target reversed the loss. It won seven of seven warm pairs versus
individual hybrid with a 1.037× paired median speedup. The 5% criterion
was missed. Calibration cost 23.36 s and cyclic remained fastest cold.

## D32R–D33 · Series routing and compatibility feedback

On [20 new Series files](large/SERIES.md) protocol beam beat individual
hybrid in seven warm pairs with a 1.110× median speedup. It lost six
pairs against the same routing search using item medians alone. File
size won cold. The initial source run exposed three timezone failures.
A [controlled version replay](large/DATEUTIL.md) reproduced all three
in every job. With original test order, the first failed call appeared
at a median 864 ms under protocol beam versus 1,211 ms under hybrid.
This is a known dependency compatibility case.

## D34–D35 · transfer from previous parallel jobs

On [32 pandas DataFrame files](large/FRAME.md), full protocol observations
from three file-sharded jobs yielded an 8.1% median paired speedup for
scenario beam over individual hybrid. Using only the first observation
was competitive. In a [repeat comparing intact files](large/INTACT.md),
the simple rule of placing the longest historical file first achieved
the lowest warm median, 2.37 s. The byte-size rule won from scratch.
No default changed.

## D36–D37 · selective file replication

[Simulating round-robin load](large/REPLICA.md) from prior job timings
kept every file intact on 4,050 NumPy lib items and reproduced whole-file
LPT. On the [known pandas groupby workload](large/GROUPBY_REPLAY.md),
it split one file and won seven warm pairs against each control. The
gain over protocol beam was only 1.1%. No default changed.

## D38 · scikit-learn project holdout

On [eleven preprocessing and metrics files](large/SKLEARN.md),
selective placement chose the same map as whole-file LPT. Its
[median paired warm speedup](large/SKLEARN_RESULTS.md) over full
individual hybrid was 1.313×. Whole-file LPT took a median 3.56 s,
versus 4.65 s for individual hybrid. File size won from scratch.

## D39 · one-observation scheduling

On [14 more scikit-learn files](large/SHOCK.md), budgeting for one
item doubling in duration beat individual hybrid in [seven of seven
blocks](large/SHOCK_RESULTS.md) at 1.126× paired median speedup.
The slowdown budget failed the adoption threshold against simpler
one-run placement. Calibration fell from 18.48 to 6.13 seconds with
one observation. Protocol beam won warm and cyclic won from scratch.

## D40 · shared process setup

On [25 scikit-learn files across releases](large/POOL.md), grouping two
parallel test files saved a paired median 651 ms against moving just
one of them away. Grouping beat individual hybrid [7/7 at 1.219×](large/POOL_RESULTS.md).
Ungrouped scenario-aware placement had the lowest median warm wall,
7.65 s. Cyclic won from scratch.

## D41 · one-run placement across pandas indexes

On [69 previously unused files](large/ELLIPSOID.md), single-run
ellipsoidal uncertainty beat hybrid [7/7 at 1.221×](large/ELLIPSOID_RESULTS.md).
Removing the uncertainty penalty won six of seven blocks against it.
The simpler placement projects payback in five jobs versus file size.

## D42 · replaying dependency failures

Across [56 pandas jobs](large/REPLAY.md), file size with dependency
priority detected the known failure in [843 ms versus 1,235 ms](large/REPLAY_RESULTS.md)
for hybrid. Robust with priority took 855 ms. The small difference
missed the adoption threshold. All jobs finished and preserved verdicts.

## D43R · cold placement using compressed size

On [52 pandas files](large/ENTROPY.md), balancing the worst of three
static estimates lost to file size in six blocks. Their equal-weight
blend [beat file size 7/7 at 1.095×](large/ENTROPY_RESULTS.md) with
no timing history. Scenario-aware whole-file placement won warm.

## D44R · NumPy transfer

The pandas blend [lost every comparison](large/COLD_NUMPY_RESULTS.md)
on 5,554 NumPy items. One file took 58% of measured phase time under
byte placement. Individual hybrid won warm at 3.51 s and compressed
size won from scratch at 4.77 s. The [protocol](large/COLD_NUMPY.md)
records an import dependency exposed by partial collection.

## D45 · split one dominant file

[Splitting the heaviest file](large/ANCHOR.md) beat whole-file robust
placement [7/7 at 1.192×](large/ANCHOR_RESULTS.md) on the same NumPy
suite. Individual hybrid still won all seven comparisons. Its median
worker duration spread was 64 ms versus 961 ms for the split policy.

## D46 · joint placement

On a [new release of the D45 NumPy panel](large/JOINT.md), scheduling
the dominant file's tests alongside intact files beat individual hybrid
[7/7 at 1.045×](large/JOINT_RESULTS.md) using one prior job. Three
scenarios won 6/7 at 1.031×. File size won from scratch.

## D47 · SciPy transfer

On [19 unseen SciPy files](large/GEOMETRY.md), all three joint
variants [lost 7/7 to individual hybrid](large/GEOMETRY_RESULTS.md).
Under the first-profile rule, unmatched IDs accounted for 27% of
phase time and concentrated on a single worker. Protocol beam won warm
and cyclic won from scratch.

## D48 · claim unseen tests first

On the [D47 SciPy replay](large/QUEUE.md), prioritizing unmatched IDs
in a shared queue beat [all nine controls in every block](large/QUEUE_RESULTS.md).
It achieved 1.163× paired median speedup over individual hybrid.
FIFO won from scratch. All workers used the same local filesystem.

## D49 · online transfer to scikit-learn

On a [new scikit-learn release](large/QUEUE_SKLEARN.md), novelty
[lost 7/7 to hybrid](large/QUEUE_SKLEARN_RESULTS.md) despite a 31 ms
worker duration spread. Three parameterizations each took over a
second under novelty. Keeping them together left only one slow case.
D40 grouped placement was fastest warm and file size won from scratch.

## D50 · parameter families

[Batching new parameterizations](large/FAMILY.md) saved a paired
median 2.48 s on three scoring cases. Matched tests cost 2.23 s
more in summed phase time. Family [lost 7/7 to hybrid](large/FAMILY_RESULTS.md)
on the scikit-learn replay.

## D51 · SciPy release holdout

On [SciPy 1.17.0](large/FAMILY_SCIPY_RESULTS.md), grouping unmatched
cases won three of seven blocks against hybrid. Whole-file LPT won
warm at 5.22 s versus 5.86 s for the family queue, despite a median
worker duration spread of just 9 ms for the queue. Cyclic won cold.

## D52 · share one file across workers

The [partial queue](large/RESERVE.md) cut SciPy collection from 6,663
to 3,137 entries and [beat individual hybrid 7/7 at 1.095×](large/RESERVE_SCIPY.md).
It won only three blocks against whole-file LPT. Cyclic won cold.

## D53 · NumPy partial queue transfer

The [same partial queue](large/RESERVE.md) beat individual hybrid
[7/7 at 1.067×](large/RESERVE_NUMPY.md) and the equivalent static
map at 1.095×. A single profile performed similarly and cut calibration
from 14.93 s to 5.08 s. Cyclic won from scratch.

## D54 · partial queue feedback

On the [known pandas dependency failures](large/RESERVE_FEEDBACK.md),
the prioritized partial queue reported failure in 906 ms versus
1,259 ms for individual hybrid. File size with priority won at 860 ms.
All 70 jobs completed the full suite.

## D55–56 · sizing a shared queue without timing history

The [three-proxy rule](large/SLACK.md) beat individual hybrid
[7/7 at 1.117× on pandas arrays](large/SLACK_ARRAY.md).
Static blend beat it in all seven blocks without calibration.

On [10,712 window and resampling cases](large/SLACK_WINDOW.md)
it beat individual hybrid 7/7 at 1.059×. Sharing a single file won
cold in six of seven comparisons with the adaptive queue. Whole-file
LPT had the best warm median on both panels.

## D57–58 · pricing duplicate collection

[Single-file stress scenarios](large/SHOCK_COST.md) beat warm
individual hybrid [7/7 at 1.162× on conversions](large/SLACK_CONVERSION.md).
The three cold queue policies chose identical routes. Whole-file LPT
won warm, while bytes was within 1% of priced on paired median time.

On [23,305 arithmetic and scalar cases](large/SLACK_ARITHMETIC.md)
priced lost to individual hybrid 5/7 and to slack 7/7. Slack won
cold at 6.41 s and beat individual hybrid 6/7 at 1.041×. Protocol
beam won warm at 6.03 s.

## D59R · parameter expansion

[Syntax-based scheduling](large/EXPANSION.md) beat individual hybrid
[5/7 at 1.054×](large/SLACK_TIME.md) but lost to slack 6/7.
The estimate missed fixture expansion and shared 61% of actual
items against a predicted 26%.

## D60 · collection and dependency feedback

[Routing files naming the changed dependency](large/FOCUS.md)
reached the first known failure in [927 ms](large/FOCUS_RESULTS.md)
versus 1,312 ms for individual hybrid. Byte placement with dependency
priority took 901 ms and completed the suite faster.

## D61–62 · prior collection without timing tests

[Count-based uncertainty](large/MANIFEST.md) beat count-only placement
[7/7 on 18,035 extension cases](large/MANIFEST_EXTENSION.md) but lost
to individual hybrid 5/7. Skips and expected failures accounted for
9.34 s outside test phases summed over source workers.

On [14,803 frame and Series cases](large/MANIFEST_CONTAINERS.md)
hedge beat hybrid 7/7 at 1.103×. It made identical decisions to sharing
the largest file on both panels. Bytes won from scratch on frames and
Series, while whole-file LPT won warm.

## D63–64 · protocol overhead uncertainty

[Interval placement](large/RESIDUAL.md) beat warm individual hybrid
[7/7 at 1.070× on 18,579 groupby cases](large/RESIDUAL_GROUPBY.md).
Nominal placement won four blocks against interval. Cyclic won from
scratch.

On [9,555 NumPy core cases](large/RESIDUAL_CORE.md) interval beat
hybrid 7/7 at 1.015×. It queued a single indivisible C fixture build
after private work and lost all seven blocks to one-profile LPT.

## D65 · indivisible native build

On a [replay of NumPy core](large/RESIDUAL_COMPILE.md), accounting for
the longest shared test cut median worker spread from 936 to 39 ms.
It beat individual hybrid 7/7 at 1.176× and the previous interval
model 7/7 at 1.161×. One-profile LPT still won five blocks against it.

## D66R–67 · changes in which worker finishes first

The [continuous model and intact file search](large/CROSSING.md)
beat warm individual hybrid [7/7 at 1.094× on SciPy signal](large/RESIDUAL_SIGNAL.md).
Checking interior crossings changed five file assignments and lost
four blocks to the endpoint rule. The original D66 aborted on a verdict
mismatch. D66R excluded one file containing upstream-marked flaky tests.

On [3,121 SciPy matrix cases](large/RESIDUAL_MATRICES.md) refine
beat hybrid 7/7 at 1.203× and lost 7/7 to reserve_one. Local search
alone beat one-profile LPT in five blocks.

## D68–69 · process reuse with identical file ownership

[Combining the two SciPy panels](large/COMBINED_SCIPY.md) cut warm
wall from 3.572 s to 2.663 s with the same assignments on three
workers. It won all seven blocks at 1.358×. The [study](large/CROSSING.md)
compares against two sequential three-worker invocations. Combined
cyclic won from scratch.

On [15,853 pandas cases](large/COMBINED_PANDAS.md) fixed ownership
won 6/7 at 1.082× with wide variation. Combined one-profile LPT was
fastest warm. Refine beat combined hybrid 7/7 and lost every block
to combined one-profile LPT.

## D70 · incremental planning

[Updating only affected loads](large/DELTA.md) retained identical
routes on six panels. Full planning ran [12.877× faster on 82 pandas
files](large/DELTA_RESULTS.md). This ratio covers scheduling alone.

On the [D71 execution replay](large/COMBINED_DELTA.md), faster
planning translated to 1.075× paired median warm speedup over the
original planner, winning seven blocks. One-profile LPT still won
four blocks against the new implementation.

## D72–73 · fitting worker overhead

[Balancing uncertainty in collection costs](large/SLOPE.md)
beat warm individual hybrid [6/7 at 1.172× on arrays and windows](large/COMBINED_SLOPE.md).
One-profile whole-file LPT was still fastest warm.

On [32,839 pooled pandas cases](large/COMBINED_LARGE.md), robust
won 7/7 at 1.171× over individual hybrid and 5/7 at 1.018× over
one-profile LPT. Three-profile LPT and fixed50 each won four
blocks against robust. The initial pooling attempt exposed an
[additional test generated during import](large/SLOPE.md#d73r-collection-amendment).
The rerun kept that case and all original verdicts.

## D74 · bounded dependency feedback

[Constrained placement](large/PREFIX.md) detected a known failure
in [874 ms versus 1,293 ms for hybrid](large/PREFIX_RESULTS.md).
Its paired gain over dependency-first bytes was only 1.010×.
All 70 jobs reproduced the three failures and finished the suite.

## D75 · keep a registration dependency together

[Collection without the registration](large/REGISTRY.md) lost exactly
one pandas case. Keeping both files on one worker preserved all
32,839 cases and [beat individual hybrid 7/7 at 1.185×](large/COMBINED_REGISTRY.md).
Gains over registered file schedules stayed below 2%.

## D76 · choose a giant file's replica count

[Two copies](large/STRIPE.md) beat individual hybrid 7/7 at 1.187×
and a live queue 7/7 at 1.052× on [29,934 pandas cases](large/COMBINED_STRIPE.md).
Three copies were competitive. Cyclic won from scratch.

## D77–78 · cold replica placement

[Single-file striping](large/COLD_STRIPE.md) won cold on arithmetic
and time. It lost every block against every alternative on
[22,078 conversion and window cases](large/COMBINED_TRANSFER.md).
Warm adaptive chose one copy and beat hybrid 7/7 at 1.192×.
One-profile LPT had a slightly lower standalone median.

## D79–81 · claim files before collection

[Dynamic byte dispatch](large/STREAM.md) needed no calibration.
It beat individual hybrid 7/7 at 1.183× on pandas conversions
and windows and [7/7 at 1.130× on SciPy](large/COMBINED_FLOW.md).
Leaving the giant pandas arithmetic file intact lost to hybrid.
[Striping that file first](large/COMBINED_GIANT.md) beat hybrid
7/7 at 1.140× but only narrowly beat static striping.

## D82 · first failure before full collection

[Prioritizing files whose historical IDs mention dateutil](large/STREAM_FAILURE.md)
detected a known failure in [794 ms](large/STREAM_FAILURE_RESULTS.md).
It beat warm hybrid 7/7 at 1.595× and dependency-first byte placement
7/7 at 1.085×. The latter was fastest from scratch. All 56 runs
completed all 2,848 cases and reproduced the same three failures.

[D83 measured ID-only calibration](large/ID_COST.md) at 426 ms.
With unchanged IDs and D82's paired savings, the model breaks even
on detection after seven uses and full completion after 21.

## D84–88 · decide replication during collection

[Counting the largest file's actual items](large/PILOT.md) needed
no prior profiles. Pilot beat warm hybrid in all 21 paired blocks
across the first three pandas panels at 1.145× to 1.229×.
On [SciPy](large/COMBINED_PILOT_SCIPY.md) helpers waited 353 ms.
On [34,671 pandas cases](large/COMBINED_PILOT_STRESS.md) the giant
ranked second by bytes and went undetected. All five studies made
the same decisions under both thresholds.

## D89–91 · asynchronous collection counts

[Scout](large/SCOUT.md) found the giant file at byte rank two and
beat hybrid [7/7 at 1.251× on 34,671 cases](large/COMBINED_SCOUT_STRESS.md).
On SciPy, maximum polling time fell from 360 to 0.14 ms at the median.
Scout also beat hybrid in all blocks on SciPy and a second pandas
combination. Warm adaptive width won every pandas block against scout.

## D92–93 · previously unprofiled suites

Scout beat warm hybrid 7/7 at [1.223× on 12,447 pandas index
cases](large/FRESH.md) and [1.082× on SciPy numerical methods](large/FRESH_SCIPY.md).
Neither suite triggered replication. Whole-file LPT beat scout in
all 14 warm comparisons and lost from scratch on both panels.

## D94 · calibration break-even

[Paired warm savings and measured load costs](large/REUSE_COST.md)
put the modeled break-even for whole-file LPT at 56 repeated pandas
index jobs or 81 SciPy numerical jobs when reloading on each run.
This assumes unchanged costs, no invalidation and fresh calibration.

## D95 · precomputed route costs

[Reading and checking a fixed local file map](large/ROUTE_COST.md)
took 25–67 µs at the median across five panels. Replacing route
planning alone in the D94 model does little for the calibration
cost. This is a local microbenchmark. No CI cache is enabled.

```sh
python3 -m research.shards.large.reuse_cost | diff - research/shards/large/REUSE_COST.md
python3 -m research.shards.large.route_cost | diff - research/shards/large/ROUTE_COST.md
python3 -m research.shards.large.route_cost build/route-cost-local.json
```

## D96–99 · transfer from a single completed run

[Reusing compact timing summaries](large/LEARN.md) beat warm
individual hybrid in 28 of 28 paired blocks on two pandas panels,
SciPy and NetworkX. Paired median ratios ranged from 1.114× to
1.332× by panel. On held-out NetworkX the learned schedule lost
all seven comparisons with both fixed collection cost and live
scout. Scout won all four panels from scratch by median wall time.

## D100–103 · vary the prior job

[Seven different source observations per panel](large/CHAIN.md)
produced paired two-job savings of 2.42% on indexes, 3.86% on
SciPy and 0.15% on pooled pandas versus plain scout. NetworkX
took 3.24% longer. No panel met the 5% criterion.

## D104–107 · rank files and leave claims live

[Live scheduling](large/LIVE.md) cut paired median warm time by
14.78–31.18% against individual hybrid across four panels. Only
SciPy cleared 5% savings for two jobs against scout. A single cost
model beat the two-model version in 19 of 28 warm comparisons.

## D108 · mixed pandas transfer

[51,911 cases in 155 modules](large/LIVE_MIXED.md) included 4,793
cases from five new suites. Robust live placement saved 24.10%
against warm individual hybrid and 0.68% over two jobs against
plain scout. All 28 parallel runs matched the serial reference.

## D109 · how much can balancing alone save?

[Warm wall-time accounting](large/BUDGET.md) shows that only SciPy
had enough imbalance for even perfect redistribution to save 5%
against scout, holding aggregate process time and outside costs
fixed. On mixed pandas the average ceiling was 0.71%. The robust
gain against hybrid there averaged 3.665 s, including 1.830 s of
lower per-worker time outside test phases and 1.182 s from balance.
Further savings against scout on this workload require reducing
work such as repeated collection and pytest protocol overhead.

```sh
python3 -m research.shards.large.budget | diff - research/shards/large/BUDGET.md
```

## D110–113 · reuse warning configuration

[A one-entry cache](large/FILTER.md) saved 2.51% against uncached
robust placement on 51,911 mixed pandas cases. It lost 2.33% on
SciPy and did not improve historical failure detection. This
experiment uses private APIs on pinned workers only.

## D114–116 · cold dependency signals

[Literal ranking](large/LITERAL.md) missed fixture-mediated
timezone cases on Series. On a second datetime panel, 42 jobs
each reproduced 133 failed calls and 44 setup errors. Literal
beat hybrid to first failed call by 40.61% at the paired median
but essentially tied live dispatch with local node priority.

## D117–119 · include fixture dependencies

[Reading fixture definitions](large/FIXTURE.md) put all three
Series failures into the initial file assignments. The first
failure arrived 13.46% earlier than with literal matching. On
datetime, both approaches started with files containing the same
number of affected cases and fixture analysis lost 0.75%.

## D120 · disjoint dependency replay

[Fixture ranking on 12,447 pandas cases](large/FIXTURE_INDEX.md)
reached the first failed call in 735 ms. Paired median detection
was 48.24% faster than warm individual hybrid and 7.33% faster
than literal ranking. Historical ID priority was 0.68% faster
when warm. Every job reproduced 18 failed calls and two setup
errors. This extends suite coverage for one dateutil change.

## D121–122 · control for Python bytecode reuse

[Matched cold and warm runs](large/BYTECODE.md) kept the same
scheduler comparisons under three cache policies. With all workers
writing, the second pandas index job reached the first failed call
in 286 ms for fixture priority versus 668 ms for hybrid. On SciPy,
robust live saved 4.72% against hybrid on the second job. A single
writer failed the 5% two-job criterion on both panels.

## D123–124 · failed mixed transfer and boundary diagnosis

The 51,911-case bytecode experiment stopped on an unexpected
timestamp rounding verdict. [Explicit midpoint tests](large/ROUNDING.md)
found five disagreements with the upstream test body in each of
pandas 2.3.2 and 2.3.3. Both releases agreed with integer nearest-even
rounding for all 30 inputs. The original generated input was lost,
so the diagnosis cannot establish what caused that particular run.

## D125 · deterministic mixed-panel restart

[84 jobs on 51,911 pandas cases](large/BYTECODE_MIXED.md) preserved
the serial verdicts with deterministic property generation. With
all workers writing bytecode, robust dispatch saved 21.14% over
two jobs versus hybrid, including 20.39% on the warm repeat.
Restricting writes to one live worker lost every warm comparison.

## D126–127 · change writers at session start

[One writer during startup, then all workers](large/HANDOFF.md)
cut cold time to first failed call by 10.28% versus live dispatch
with all writers. Repeat detection took 0.26% longer. Two-job wall
savings against the same control were 1.55% on pandas indexes and
0.87% on SciPy. Both panels passed the predefined thresholds.

## D128 · NetworkX bytecode transfer

[Switching writers on 2,244 graph cases](large/HANDOFF_GRAPH.md)
saved 3.12% versus writing on all workers and 9.84% versus a
single writer over two live jobs. Combined with robust placement,
it saved 31.28% against hybrid with all writers. These are local
same-release job pairs.

## D129–132 · transfer ordinary bytecode between releases

[Seven paired blocks per panel](large/TRANSFER_CACHE.md) compared
robust live placement to individual hybrid under identical full
reuse. Target savings were 25.09% on NetworkX, 15.67% on SciPy
and 21.39% on 51,911 mixed pandas cases. A separate half-budget
rule saved 1.86% versus empty caches on mixed pandas, missing the
5% threshold despite seven wins. On the dateutil replay, fixture
priority with half-budget reuse reached the first failed call in
737 ms and preserved all 18 failures and two setup errors.

## D133–134 · estimate the restore cost per file

[A cutoff fitted on pandas](large/IMPORT_COST.md) admitted compiled
files of at least 14,174 bytes. Holding robust placement fixed, it
saved 10.70% on NetworkX and 6.02% on SciPy versus full local reuse,
including validation and linking. Counting the source job reduced
these gains to 4.95% and 2.79%. Concurrent full restore missed the
5% target on both panels.

## D135–138 · separate uncertainty from live scheduling

[Independent file intervals](large/BOX.md) changed the initial
placement on 23 of 28 paired blocks versus single-model dispatch.
Single beat individual hybrid in all 28 comparisons with matched
full restore. Paired median target savings ranged from 16.72% to
27.12%. Neither uncertainty rule met its criterion on any panel.
[The largest imbalance](large/BOX_BUDGET.md) left by single was
1.04% of target time. Reducing total work is the next priority.

## D139 · predicting dependency exposure

[Cost-normalized dateutil exposure](large/EXPOSURE.md) reached
the first failed call 48.56% earlier than hybrid but 0.72% later
than fixture priority in paired comparisons. All 35 targets kept
18 failures and two setup errors. Restore took longer at the
median than dispatch through failure on each live arm.

## D140 · isolate the SciPy split decision

[Keeping the same ranking but disabling striping](large/BOX.md#d140-result)
saved 5.91% against the independent interval policy and reduced
worker imbalance by 179 ms. It still trailed single by 4.02%.

## D141–144 · group bytecode by directory

[Directory-relative restore](large/DIRECTORY.md) missed the 20%
restore target on indexes, NetworkX and SciPy. The mixed pandas
source scout failed an upstream Unicode uniqueness assertion
before any target ran. The failed attempt remains documented.

## D145–146 · overlap restore and startup

[Background restore](large/PREFETCH.md) cut target time by 4.83%
on the dateutil replay and 11.78% on NetworkX versus serial cutoff.
Median time to first failed call fell from 596 ms to 488 ms.
Ordering transfers by source timestamps reduced collisions but
saved less than 0.3% against lexical order on either panel.

## D147 · one mixed replication

[The predefined repeat](large/DIRECTORY.md#d147-result) matched
all 51,911 verdicts on 35 targets. Single-model dispatch saved
21.28% versus hybrid with matched directory restore. Neither
directory optimization met its threshold. The earlier source
failure remains unexplained.

## D148–152 · test a shortcut for empty output

[The descriptor capture experiment](large/CAPTURE.md) regressed
live time by 2.25% on NetworkX and 0.86% on SciPy. The three
pandas panels rejected the experiment before measurement because
their installed settings disable capture. Those same settings
enable JUnit output, motivating the next experiment.

## D153–155 · combine passing JUnit events

[The JUnit experiment](large/JUNIT.md) preserved XML and verdict
checks on 12,447 index and 34,671 pooled cases. Live completion
improved 2.71% and 1.17%, respectively. Index detection regressed
2.29%. Mixed stopped on another Unicode uniqueness disagreement
in block five. The four completed blocks remain available only
for verification. Keep stock reporting.

## D156 · isolate the Unicode discrepancy

[All 56 fresh serial processes](large/UNICODE.md) matched on
pandas 2.3.2 and 2.3.3, including 112 executions of the focal
variants. These small collections do not resolve the two mixed
suite failures. Keep the full verdict gate.

## D157 · replay complete worker histories

[All 28 fixed assignments](large/WORKER_HISTORY_RESULTS.md)
matched their serial references across 1,451,128 case executions.
Moving the Unicode file first left 444 cases before the Index
variant on both releases. The original order had medians of
16,574 and 12,727. [This replay](large/WORKER_HISTORY.md)
uses previously successful assignments and leaves the cause
of both live disagreements open.

## D158 · reserve a historically unstable file

[Minimax placement](large/ANCHOR_ORDER.md) saved 21.10% over
individual hybrid in seven wins on 51,911 pandas cases. It lost
all four comparisons where its plan differed from simply moving
the file first. [Full timings](large/ANCHOR_MIXED.md) include
source collection, cache restore and hybrid calibration.

## D159–161 · measure actual failure receipt

[The local coordinator](large/NOTICE.md) received the first failed
call 39.07–48.31% sooner with fixture priority than individual
hybrid on three pandas panels. Both arms delivered live notices.
Completion improved 9.12–14.42% with every verdict preserved.
All three panels exercise the same dateutil transition.

## D162–165 · choose how many workers share the largest file

[Variable-width dispatch](large/ELASTIC.md) beat individual hybrid
in 28 of 28 cross-release blocks, with paired median target savings
of 14.45–29.31%. Two workers on the leader beat three on both
pandas panels at the median. NetworkX and SciPy never split.
Fixed setup reproduced every width decision. No panel cleared
both stronger live controls by the required margin.

## D166–167 · test a predicted change in stripe width

[One of 302 subsets](large/WIDTH_SENSITIVITY.md) qualified for
a fresh trial. In the selected SciPy suite the expected width
disagreement fell from six of seven scouts to zero. Elastic
saved 12.49% against hybrid. [Fresh measurements](large/WIDTH_TRIAL.md)
put the largest file below one third of modeled work in every
block. No evidence here supports adding setup scenarios.

## D168–171 · restore shared imports during startup

[Quorum admission](large/QUORUM.md) preserved every verdict on
189 targets. Live dispatch saved 15.12–31.47% against matched
hybrid, including 58.71% earlier first failure receipt on Index.
Holding dispatch fixed, admission alone missed the adoption
criterion on all four panels. Many extra modules arrived after
workers had already created a destination.

## D172–173 · decide when each import should arrive

[Deadline scheduling](large/TIMELY.md) used identical cache
candidates across background arms. Chronological merge reduced
median publication collisions from 71 to one on Index and 101
to two on NetworkX versus two-pass quorum. The pessimistic
model lost to simpler scheduling on both panels. Point produced
the earliest median coordinator receipt on Index at 415 ms.

## D174–177 · minimize worst relative loss under uncertain deadlines

[Regret scheduling](large/REGRET.md) chose the slowest assumed
rate on all 28 scouts. It missed adoption on all four panels.
With identical cache scheduling, live placement saved 14.81–33.96%
against individual hybrid. The 51,911-case pandas panel saved
22.56% over hybrid and only 0.83% over single.

## D178 · shared setup on scikit-learn

[Grouping files mentioning n_jobs](large/POOL_SIGNAL.md) beat
individual hybrid by 6.56% on 3,851 cases, winning seven of seven.
The existing manual pair was faster. Byte routing won from scratch.

## D179–180 · live claims with shared setup

[Two scikit-learn release transfers](large/POOL_QUEUE.md)
preserved all 112 target jobs. The three-profile queue saved
11.36% and 18.85% against hybrid but missed stronger controls.
Zero-profile grouping beat static byte routing in 14 of 14
paired comparisons, saving 7.80% and 17.07%.

## D181 · new parallel test files

[On eight new scikit-learn files](large/FANOUT.md), syntax-aware
grouping lost to hybrid by 34.14%. Three files concentrated 4.55 s
of phase work on one worker. Ungrouped live bytes beat hybrid in
all seven comparisons with a paired median saving of 15.31%.

## D182 · separate grouping from live claims

[On the original 25 files](large/COLD_QUEUE.md) grouped and
ungrouped live bytes both beat static bytes in six of seven
blocks. Grouping lost the direct comparison by 1.82%. Retain
all blocks despite a host clock discontinuity during the run.

## D183–186 · let idle workers take setup-heavy files

[Two-ended work stealing](large/STEAL.md) saved 39.60% against
fixed grouping on eight files. The combined 33-file run preserved
4,069 verdicts and saved 8.63% over individual hybrid. Ordinary
live bytes beat stealing in all seven combined runs. Its paired
median savings against hybrid were 12.43% without calibration.

## D187–193 · hedge historical timings with current file size

[Prefix shortfall](large/FRONTIER.md) beat individual hybrid
in every warm block on the combined scikit-learn, NetworkX,
SciPy integration and interpolation, and scikit-learn fanout
panels. It lost by 5.08% on pooled pandas and 22.27% on a new
SciPy optimization holdout. A single expensive file dominated
both losses. For the pandas Index regression, fixture priority
with live bytes reached the first failed call at 745 ms against
1,499 ms for hybrid. Adding history did not improve that median.

## D194 · split the largest pandas file

[The final completed experiment](large/PEAK_WIDTH_POOLED.md)
compares whole files and two split policies with hybrid. The
[planned SciPy follow-up](large/PEAK_WIDTH.md#interrupted-scipy-follow-up)
stopped before completion.
