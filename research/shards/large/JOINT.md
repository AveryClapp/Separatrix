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

## Results

[All 77 jobs](JOINT_RESULTS.md) matched all 5,554 reference items
including six skips or expected failures. Every ID matched the prior
release. The heavy file was test_linalg.py. The three-scenario policy
beat D45's split in every block at 1.105× paired median speedup.
It beat individual hybrid 6/7 at 1.031× and missed the adoption rule.

The first-profile variant had the lowest median warm wall, 3.37 s.
It beat individual hybrid 7/7 at 1.045× and the three-scenario variant
7/7. This supports joint placement on this panel. It gives no evidence
that keeping multiple scenarios is worth the calibration cost here.
The first-profile policy collected 6,436 entries versus hybrid's 16,662.
Its worker process duration spread was 142 ms, close to hybrid's 132 ms
and much lower than D45's 908 ms in this replay.

File size won from scratch at 4.93 s. One calibration job took 4.70 s
versus 14.09 s for three. The same panel informed the algorithm and
only the target release was held out. Timings are local with three
fresh processes, including setup through teardown and verification.
Installation and the serial references are separate.

## Reproduction

Use isolated environments and a fresh path. The masked-records import
from [D44R](COLD_NUMPY.md) applies to every worker. The last command
checks the committed archive offline.

```sh
for v in 2.3.1 2.3.2; do
  uv venv --python 3.12.16 "build/joint-$v"
  sed "s/numpy==2.2.5/numpy==$v/" research/shards/large/requirements.txt > "build/joint-$v.txt"
  uv pip install --python "build/joint-$v/bin/python" -r "build/joint-$v.txt"
  "build/joint-$v/bin/python" -m research.shards.large.joint build/joint-local
done
python3 -m research.shards.large.joint_report build/joint-local
python3 -m research.shards.large.joint_report | diff - research/shards/large/JOINT_RESULTS.md
```
