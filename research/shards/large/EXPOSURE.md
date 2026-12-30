# D139 · uncertainty in the cost of reaching a dependency

D135 changed initial assignments without beating a single cost
model on passing jobs. Test a different objective on the historical
D120 dateutil replay. Freeze before timing. Use only the source
release to predict which files expose many cases to the change.
This is another measurement of a known dependency regression.

## Score

Count source node IDs mentioning dateutil in each file (H). Maintain
D120 within-file priority and no striping. Prefer positive H, then
rank the remaining files by descending source protocol plus 50N.
Use three orders for the positive files.

* Count ranks by H alone.
* Point ranks by H / (50N + HT/N), for N cases and total protocol T.
* Upper ranks by H / (max(50N, min(C,500N)) + HT/N + E)
  for observed collection C and D135 excess E.

Break ties by descending point whole-file work then source order.
The point proxy assumes exposed cases cost the file mean. Upper
allows the entire excess to land on exposed cases. It minimizes
the exposure rate over that interval for each file. If each exposed
case has a common small independent failure probability p, chance
of any failure among H is 1 − (1 − p)^H, approximately Hp.
Ranking by probability divided by time minimizes expected detection
time for independent, serial, indivisible batches with known costs
by pairwise exchange. Real workers run concurrently, can report
early and can see correlated failures. Rate is a heuristic here.

## Measurement

Use the D129 source scout with an extra summary storing exposure
counts. Use the same immutable wheels, fresh serial references,
unrestricted restore, writer switch, oracle, order, claim, phase
and event checks on all five arms. Include D120 fixture ranking
(live) and individual hybrid (median). All jobs run to completion.
Charge score computation, summary write and read. Shuffle seven
fresh paired blocks with seed 8115. Report first setup error,
failed call and either, paired savings for failed call and either,
full wall and two-job totals. Require four wins and 5% median
improvement to first failed call against fixture and hybrid,
four wins and 2% against each ablation, and no more than 2% slower
completion than fixture. Retain all misses.

Use the [D129 environment and timing boundaries](TRANSFER_CACHE.md).
Only exposure arms read the enhanced scout summary. All arms
pay for writing it in pair totals. No target failures or target
node IDs inform the rates. Local priority uses the IDs collected
on that worker.

```sh
build/d33-env/bin/python -m research.shards.large.transfer_cache index build/exposure.json --exposure
python3 -m research.shards.large.transfer_report index build/exposure.json --exposure
```

## Result

[All 35 target jobs](EXPOSURE_INDEX.md) reproduced 12,447 verdicts
including 18 failed calls and two setup errors. Upper saved 48.56%
to first failed call against hybrid and 13.55% to completion. It
missed the stronger controls. Paired detection was 0.72% slower
than fixture, 4.21% slower than count and 3.57% slower than point.
The separate arm medians were 742 ms for upper and 746 ms for
fixture. Pairing before taking the median reverses that small
difference. Keep the paired criterion.

Count launched the same three files as fixture in all seven
blocks. These files contained all 18 failed calls. Both cost
models changed that set every time, reaching files containing
10 failed calls at the median. This measures initial exposure,
not how many calls ran before the first failure. After excluding
restore and profile read, median time from dispatch to first
failed call ranged from 320 to 335 ms across the four live arms.
Restore alone took 390–417 ms at their medians. For this change,
further improvements to restore could matter more than small
differences in ranking. The study does not establish transfer
to a second dependency.
