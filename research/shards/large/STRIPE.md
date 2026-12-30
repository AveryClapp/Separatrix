# D76 · how many workers should collect a giant file?

Pool D58 arithmetic then D59R time on pandas 2.3.2 → 2.3.3 for
the first time. D58 alone showed whole-file imbalance. The largest
source file contains 12,871 items and took 7.97 s of the two suites'
14.42 s first-profile protocol time. Assigning every worker this file
duplicates collection twice and can require repeated fixture teardown
at queue boundaries. Can two copies suffice?

Freeze a static alternative. Rank files by first protocol time plus
D72 fitted overhead per case. Stripe only the heaviest file by ordinal
modulo width in manifest order. For each width 1, 2 and 3, charge
the actual prior protocol sums of the respective stripes plus full
collection on each participating worker. Greedily add remaining
files in rank order to the least loaded worker at the fitted rate.
Improve by at most four best single moves or pair swaps of intact
files, never emptying a worker. Minimize worst excess over the
single-copy average at both fitted and 50 µs collection rates,
breaking ties by narrower width. Affine loads make endpoint checks
sufficient for this interval. Width one is the intact control.
Target workers stripe locally after collection. New or removed IDs
can shift the stripe assignments, a risk for transfer.

Use D73R harness and charges with three workers, exact serial
references, complete phase and ID checks, seven shuffled blocks,
seed 2101. In order before shuffle use cyclic, individual hybrid,
three-profile LPT, one-profile LPT, D71 delta with optional live
queue, D72 robust, width one, width three, adaptive width. Charge
one prior job per suite for all stripe methods. Compare warm, first
use and scratch, report item copies and process spread. Require
four wins and 5% lower paired median warm time against each control
to favor adaptive width. No designated failures. These are known
suites in a new combination.

## Result

[All 63 runs](COMBINED_STRIPE.md) preserved all 29,934 outcomes.
Adaptive selected two copies. It beat hybrid in seven blocks at
1.187× and the live queue in seven at 1.052×. Its paired ratio
against three copies was only 1.006× with four wins. Three copies
had a slightly lower standalone median (7.463 versus 7.469 s).
The adoption threshold failed.

Two copies cut collected items from 55,676 to 42,805 relative to
three, but median worker spread increased from 197 to 427 ms.
Calibration added 12.14 s before loading, leaving cyclic fastest
from scratch at 8.760 s. This motivates a cold experiment.

## Reproduction

Use the [D59R environment](EXPANSION.md) and a fresh result path.
The last line verifies the archive offline.

```sh
build/series-2.3.3/bin/python -m research.shards.large.combined stripe build/stripe-local.json
python3 -m research.shards.large.combined_report stripe build/stripe-local.json
python3 -m research.shards.large.combined_report stripe | diff - research/shards/large/COMBINED_STRIPE.md
```
