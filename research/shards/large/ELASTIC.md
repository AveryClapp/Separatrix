# D162–165 · pay for only the stripes needed

D158 lost all four changed placements to a simple intact queue.
D140 found a split penalty in SciPy. Yet on the D138 source
scouts the pooled leader represented about 53% of protocol time.
Try two workers on the leader and release each to the queue as
soon as it finishes. A mandatory private file after a stripe
can strand work. A third copy can impose avoidable collection.

## Model fixed before fresh runs

Keep single's queue order. Model each file by its scout protocol
plus setup, under three scenarios shared across files. Setup in
microseconds is 50 times case count, observed collection capped
at 500 times count, or uncapped observed collection. For width
k from one to three, use the measured cyclic residue sums and
charge every replica full setup. Reject widths above case count.

For each scenario take the maximum of the largest unsplit file,
the heaviest stripe with setup, and one third of total work
including k − 1 extra collections. Divide by the original work
in that scenario. Choose the width minimizing the worst such
fraction, breaking ties toward fewer copies. Each component is
a ratio of affine functions with positive denominator, bounded
by its largest vertex value over the scenario hull. This solves
the minimax problem for this lower bound only. It ignores process
skew, fixture reuse across tests, protocol changes and queue tails.

Width one uses normal whole-file dispatch. At width two the
third worker takes file two. At width three all start on the
leader. After the first file all claim in descending queue order.
Compare individual hybrid, single, release (single's unchanged
split decision with immediate claims) and elastic (new width).
Keep three workers and identical directory cutoff for all arms.

## Evaluation

Use fresh D147-style blocks on pooled pandas, mixed pandas,
NetworkX and SciPy in order. Seeds 10162–10165. These panels
are known and the pandas panels overlap. Only source data informs
placement on the newer release. Retain seven shuffled blocks,
serial validation, property checks, exact verdict and coverage
checks, failure context and all cost boundaries. Stop a panel
on disagreement. No designated failures here. Require four wins
and 5% paired median target savings against hybrid, four wins
and 2% against both live controls per panel. Show decisions and
keep misses even on identical plans.

## Reproduction

Use [D129's environments](TRANSFER_CACHE.md) and D147's identical
directory cutoff in each target arm. Each source runs one scout.
Time loading on each target and include the three prior profiles
and write in hybrid scratch costs. Target times include restore,
routing, publication, processes and ledger checks. Pair adds the
source job with telemetry. No provider queue delay is modeled.

```sh
for spec in 'pooled series-2.3.3' 'mixed series-2.3.3' 'graph nx-3.5' 'numerical family-1.17.0'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.transfer_cache "$1" "build/elastic-$1.json" --elastic || exit 1
  python3 -m research.shards.large.elastic_report "$1" "build/elastic-$1.json" || exit 1
done
```

Omit the final path in the report command for archived replay.
The offline audit reconstructs initial placement from each scout,
checks the observed claim sequence and case membership, and
counts extra collections against the selected width. Phase time
includes setup and teardown. Collection and elapsed worker time
can include concurrent activity and waiting.

## D162 · pooled pandas

[Two stripes won five of seven paired comparisons](ELASTIC_POOLED.md)
against each live control. Savings reached 18.21% against hybrid
and 2.69% against single. The 1.16% against release missed the
2% threshold. Median summed collection fell by 128 ms against
release while the longest worker's excess over the mean rose by
21 ms. These are differences of medians, not causal estimates.

An exploratory replay collapsed every setup scenario to 50 µs
per case, keeping the new width options. It also chose two in
every block. The observed gains provide no evidence for the
extra setup scenarios on this panel. Include this offline
diagnostic on all remaining panels.

## D163 · mixed pandas

[All seven blocks](ELASTIC_MIXED.md) favored elastic over all
three controls. The paired median savings were 22.73% versus
hybrid, 1.33% versus single and 1.96% versus release. Both live
comparisons missed 2%. Despite the larger suite, elastic again
always chose two and fixed setup would have done the same.
The median excess of the longest worker increased to 97 ms
while summed collection fell to 4,626 ms. The new runs preserved
every verdict. The older Unicode discrepancies remain unresolved.

## D164–165 · NetworkX and SciPy

[NetworkX](ELASTIC_GRAPH.md) saved 29.31% and
[SciPy](ELASTIC_NUMERICAL.md) saved 14.45% against hybrid.
Every live method left the leader intact in all fourteen blocks.
Here their placement rules coincide. Timing still varies with
planning, runtime and claims. For example, SciPy release beat
single by 3.62% despite identical initial placement. This limits
what we can infer from small differences on seven repetitions.

Across all four panels the fixed setup replay agreed with the
minimax choice on 28 of 28 scouts. Elastic beat hybrid in all
28 comparisons, but single also won all 28. No panel met the
full adoption criterion. Retain single as the live control.
The promising observation is the option of using two workers
on one expensive file. Establishing the value of uncertainty
requires workloads where the scenario set changes decisions.
