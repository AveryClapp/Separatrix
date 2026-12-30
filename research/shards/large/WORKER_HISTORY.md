# D157 · intervene on worker history without changing placement

D144 and D154 stopped on different variants of a pandas test
using a lone surrogate. All 56 short D156 runs agreed. On D147
the first focal case followed 15,009–17,673 cases in source
scouts and 10,639–14,219 in target single-model jobs with
directory cutoff. Test the effect of moving its file earlier.

## Design fixed before measurement

Take the seven complete D147 source scout and seven target
single_compact assignments. These were successful schedules.
Replay all three worker memberships concurrently in fresh pytest
processes, with one file collection at a time, identical within-file
selection and ordering, deterministic property settings and legacy
NumPy seed hook. Use an empty isolated writable prefix per job.
Hold each assignment fixed. Compare the original order with moving
tests/base/test_unique.py to the front of its own worker. Preserve
all other relative orders and all case memberships. Shuffle the
four combinations of release and order per block with seed 10157.
Run once per cell. No adaptive claims, profile calibration or
target cache transfer during replay. This isolates order under
a new protocol. It cannot reconstruct either lost failing worker.

Check every collection ID, execution order, property ID, phase
and exit status. Retain disagreements and fail the reliability
gate on any drift. Continue the fixed diagnostic sample after a
test failure. Stop for malformed or incomplete runs. Retain
the mapping to the archived plan, per-worker phase traces,
per-file collection times, process and job wall, plus time to
the first unexpected failed phase. Derive the complete preceding
case sequence from the plan and validate it against observed IDs.
Report elapsed times descriptively even when verdicts disagree.
Do not rank disagreeing arms as faster. No inference of reliability
from absence of failures in fourteen jobs per order.

## Reproduction

Use the D147 pandas interpreters with unmodified installations.
No scheduling model is trained. The old assignments are inputs,
so reported replay times exclude loading and validating D147.
Include reconstructing the plan, process startup, pytest and
reading and matching IDs. The offline comparison checks archived
phase traces against the original serial references. Each worker
retains a phase-pattern dictionary with one index per executed
case, plus its ordered list of case indices. Use the shard prefix
before the reported case to recover earlier IDs. Worker numbers
are zero-based. The runner stores each completed diagnostic job
immediately. The reporting command rejects incomplete sets and
exits unsuccessfully if any completed job disagrees.

```sh
python3 -m research.shards.large.worker_history build/history.jsonl
python3 -m research.shards.large.worker_history_report build/history.jsonl
```
