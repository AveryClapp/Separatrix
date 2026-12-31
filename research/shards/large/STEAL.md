# D183–185 · release setup work to idle peers

D181's unconditional group reduced summed phase time but
concentrated work on one process. D182's 25-file comparison
did not separate grouping from ordinary live claims convincingly.
Test a queue that preserves setup affinity only while peers have
other work.

## Protocol fixed before timing

Use D181's eight-file stress panel first, then D179 and D180's
25-file panels in release order 1.9.0 and 1.8.0. Seven shuffled
blocks each with seeds 10183–10185. Keep three fresh workers,
version pins, global and per-ID seeds, serial reference check,
exact claim and phase checks, skips and expected failures.
No designated failures. Record both monotonic and civil elapsed
time for each job to flag possible clock discontinuities over a
second without filtering any block.

Compare median individual hybrid, static bytes, live bytes,
fixed text group, steal and spread. All except hybrid use no
calibration. Charge hybrid's three historical jobs and extraction
in scratch, profile read in warm and scratch. Include all file
discovery, scheduling, process startup, fixture and phase time.
Neither source timing nor target outcomes affect the cold methods.

Use D179's n_jobs text signal. With a nonempty group leaving at
least two ordinary files, start worker zero on the first marked
file in manifest order and the other two on the largest ordinary
files. Store remaining ordinary work by descending bytes followed
by the rest of the marked files in reverse manifest order.
Worker zero takes the rightmost remaining marked file when
available. All other claims take the leftmost remaining file.
Thus an idle peer can steal marked work immediately when ordinary
work runs out. If worker zero consumes the marked tail, it joins
the front. For spread, start all marked files first in manifest
order with ordinary live claims, then ordinary files by descending
size. Fall back to live byte order if the group is empty or leaves
fewer than two ordinary files.

The interval of unclaimed work shrinks by one per atomic claim,
with no duplicates or intentional idling. For fixed independent
file times, equal worker starts and free dispatch, a work-conserving
list schedule finishes within total work divided by three plus
two thirds of the longest file time. All workers must have been
busy up to the last finishing file's start. Actual process startup,
shared setup and concurrent execution violate those assumptions.
The policy reacts to unknown durations without estimating them.

Require four wins and 5% paired median warm savings against
hybrid and fixed grouping, four wins and 2% against each other
control. Report scratch and active workers touching marked files.
Retain all misses. These panels were selected from past results.
