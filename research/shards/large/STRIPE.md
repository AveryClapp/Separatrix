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
