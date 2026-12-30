# D48 · late assignment for unseen tests

Freeze a scheduling replay on D47's known SciPy release transfer.
Keep the D47 panel, D23 environments, full verdicts, phases, three
processes, source calibration, isolated working directories and
independent serial references. Use no target timing or failure data
in planning. No known failures are designated.

D47 concentrated 3.02 seconds of unmatched tests on one worker.
Try letting workers claim batches as they finish instead of committing
all work before the first test runs. Each worker collects independently
and derives the same ordered queue. Serialize claims in an append-only
local file protected by an exclusive advisory lock. Keep upstream
pytest setup, call and teardown for each item. End fixture scope at
batch boundaries and include this cost. Require agreement on the queue,
exact ownership and order within each worker, every test once and all
phase verdicts. Charge planning, publication, dispatch and validation.

Use three queue policies. FIFO batches eight consecutive collected
items without history. Duration uses the first source protocol times,
replacing missing values with the source median. Novelty places every
unmatched ID first in collection order. For both timing policies,
sort remaining items by descending predicted duration with stable
ties. Give each missing ID and each item predicted at least 20 ms
a separate batch. Pack remaining runs in groups of at most eight.

Run the D36 six controls then D47 joint_one, FIFO, duration and novelty,
shuffled each of seven blocks with seed 2073. Measure paired warm
ratios, ranges and wins for novelty. Favor it with four wins and at
least 5% lower median paired wall against every control. Also compare
each queue with hybrid and protocol beam. Charge full history loading
on first use, one source job for joint_one and timing queues, none
for FIFO, cyclic or bytes. Preserve negative results. Local process
coordination and known suites limit generalization.

## Results

[All 70 target jobs](QUEUE_RESULTS.md) reproduced the 2,045-item
reference including 17 skips or expected failures. Novelty met the
warm criterion against every control in this replay. It beat individual
hybrid 7/7 at 1.163× and the duration queue 7/7 at 1.147×. FIFO was
the closest competitor at 1.083× paired median speedup for novelty.

The novelty queue cut median worker duration spread to 6.64 ms from
1,706 ms on hybrid. A worker still received a median 60% of unmatched
phase time. Starting those tests early let other workers take more of
the remaining work. Summed worker duration rose from 15.75 s to 16.30 s.
This local wall reduction does not establish lower compute consumption.

FIFO won from scratch at 5.85 s. Novelty took 5.44 s warm and 10.48 s
from scratch with one prior job. Workers collected the full panel. The
446 claims cost 3.67 ms summed across processes, already included in
wall. This known workload motivated the policy. The advisory file lock
assumes a shared local POSIX filesystem. Claims cannot recover a crashed
worker and incomplete jobs are rejected.

## Reproduction

Use [D23 environments](TRANSFER.md) and a new output path. A single
host must run all workers. The last command checks the archived queue
order, worker claims and measurements offline.

```sh
build/d23-old/bin/python -m research.shards.large.queue_trial build/queue-local
build/d23-new/bin/python -m research.shards.large.queue_trial build/queue-local
python3 -m research.shards.large.queue_report build/queue-local
python3 -m research.shards.large.queue_report | diff - research/shards/large/QUEUE_RESULTS.md
```
