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
