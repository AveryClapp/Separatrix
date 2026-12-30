# D126–127 · change bytecode writers at pytest session start

D121's single writer cut cold detection by 10.19% relative to
all workers writing. It cached fewer modules, and the second
live job took 2.54% longer. On D122 the second live job took
4.56% longer. Can we retain the first advantage without the second
cost? Freeze this test while D125 is in progress.

During interpreter startup and pytest configuration only worker
zero writes bytecode. At pytest session start, before normal file
collection, allow all workers to write. Dependencies imported late
may still incur duplicate writes. Workers collecting distinct files
can now populate the shared prefix. Check the initial flags at
the transition and verify that all finish with writes enabled.
Measure the policy in both jobs. Include transition costs inside
worker process time. No background tasks or external cache.

Repeat D121's failing index suite and D122's SciPy transfer with
fresh seven-block shuffles, seeds 5111 and 5112. Compare live
switch, live one, live all and individual hybrid all. Give each
arm a fresh empty prefix for two consecutive jobs. Retain the
original paired wall, scratch costs, profile, coverage, fixture,
claim and failure checks. Use the same source observations and
independent serial validation. Charge all source and read costs
exactly as in D121–122.

Seek at least four wins and 5% paired median first-job failed
call savings against live all on indexes, with no more than 2%
paired median regression on the second failed call. Also require
two-job wall within 2% of both live baselines on both panels.
Report the single writer and hybrid comparisons separately. These
are known suites. No claim of transfer to a hosted runner.
