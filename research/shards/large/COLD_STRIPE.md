# D77 · cold stripes under a single file shock

D76's calibration cost more than the warm job. Freeze a replay on
that known panel with no history for the new policies. Use D55's
three target proxies (bytes, fast compressed bytes, test and
parameter markers). Normalize each to unit sum. Use D55's file order
by descending maximum share and place private files by descending
sum of shares on the least loaded worker. Give shared files to all
workers, striping locally by ordinal modulo three.

For each shared prefix from zero through all but three files, score
the worst worker under any proxy and a tripling of protocol work in
any one file. Predict equal shares of striped work and charge 1/4
of file weight for collection on each owner. Thus worker score is
the sum of its work and collection plus twice its largest assigned
work portion. This is exact for the stated model. Minimize the
maximum, breaking ties toward less replication. The coefficient and
shock size are hypotheses, and D76 already revealed the giant file.

Use D76 accounting and safety checks, seed 2102, seven blocks. Shuffle
cyclic, median hybrid, adaptive, D55 single and slack queues, static
single and slack with identical routes, then minimax stripes. Charge
all feature reads and planning. Record cold and warm walls, counts
and process spreads. Require four wins and at least 5% lower paired
median scratch time against every cold control for adoption.
No designated failures.

## D77 result

[All 56 comparisons](COMBINED_COLD_STRIPE.md) retained every case.
Minimax striped two files. The resulting 2.79 s median worker spread
and 8.628 s median wall lost to cyclic in all seven blocks. Reject
the model on this workload.

Static sharing of just the top file was fastest cold at 7.376 s.
It beat its matched live queue 7/7 at 1.010×. With the three-file
slack route, static lost all seven to the queue. Warm adaptive
was fastest at 7.197 s, but calibration raised scratch to 19.543 s.

## D78 transfer protocol

Before inspecting routes, apply the unchanged D77 policies to a new
combination of D57 conversions followed by D56 windows. These panels
were previously studied individually and are disjoint from D76.
Use the same environment, reference and accounting rules with seed
2103. Insert byte LPT after cyclic and one-profile LPT after median
in D77's list. Test the exploratory D77 cold winner static_single
against every cold alternative with the same four wins and 5%
threshold. Report comparisons against warm hybrid and adaptive.
Preserve all target additions and skips. No designated failures.

## D78 result

[All 70 jobs](COMBINED_TRANSFER.md) preserved 21,908 historical
IDs plus 170 additions, with exact target phases. Static single
lost every block against every alternative. It striped
tests/tools/test_to_datetime.py (571 ms of pooled serial phases)
while leaving tests/resample/test_datetime_index.py (2,417 ms)
on one worker. Median worker spread reached 4,295 ms. The
two-file slack queue won cold at 6.001 s despite also keeping
that expensive file private. The route changes private ownership
as well as queue volume, so this does not isolate queue size.

Warm adaptive chose width one and beat individual hybrid 7/7
at 1.192×. It won only four blocks at 1.006× against one-profile
LPT, which had the lowest standalone warm median (5.499 s).
Both cost over 12 s from scratch. Neither cold proposal warrants
adoption across panels.

## Reproduction

Use the [D76 environment](STRIPE.md) with fresh output paths.
The final command in the loop audits the committed evidence offline.

```sh
for study in cold_stripe transfer; do
  build/series-2.3.3/bin/python -m research.shards.large.combined "$study" "build/$study-local.json" || exit 1
  python3 -m research.shards.large.combined_report "$study" "build/$study-local.json" || exit 1
  name=$(printf '%s' "$study" | tr '[:lower:]' '[:upper:]')
  python3 -m research.shards.large.combined_report "$study" | diff - "research/shards/large/COMBINED_$name.md" || exit 1
done
```
