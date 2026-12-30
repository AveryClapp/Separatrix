# D46 · joint placement of tests and intact files

Freeze before measuring NumPy 2.3.1 → 2.3.2. Reuse the D44R panel,
including its explicit masked-records worker import, and environments
with only NumPy versions changed. The suite is familiar and the target
release is new. Use D45 calibration, timing and verdict checks, fresh
references and identical three-worker isolation. No failures designated.

D45 split the largest file before considering other work. It placed
4,334 items on one worker and 53 on another. Instead give the scheduler
one queue of tasks. Apply D45's dominant-file threshold, replacing the
largest file with individual tests when it exceeds one third of the
sum of file peaks. Charge the replicated file's collection to each
worker. All other files remain intact. Order tasks by worst cost
across source jobs, then assign each to the worker with smallest
resulting peak across those scenarios. Break ties by resulting total,
then worker index. Keep manifest order on task ties. Use 50 µs per
collected item. Publish the split file's exact historical ID assignments
to workers. Assign new IDs cyclically in their order among new tests
within the file. Keep upstream order within workers.

Run D36's six controls then D40 robust, D45 anchor, joint_one (first
profile), joint_point (per-item medians) and joint (three scenarios).
Use seven shuffled blocks with seed 2071. Report preparation, planning,
worker spreads, first use and scratch costs. Charge full history loading
and reconstruction to first use and only the first prior job for
joint_one calibration. Favor joint with four wins and 5% lower paired
median warm wall against every control. Compare each variant against
individual hybrid separately. Keep all skips and abort on drift.
