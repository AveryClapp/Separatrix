# D42 · dependency failures without calibration

Freeze before re-running D33's three known timezone compatibility
failures. Keep D33 environments, exact checks and archived D32R history.
Test whether full-file scheduling can shorten time to first failed
pytest call report while preserving complete execution. The failures
are known. No claim of prediction on unseen regressions.

Use the four D33 methods in original order, followed by robust,
robust_first, bytes, bytes_first. Robust is D40 scenario-aware whole-file
placement without manual grouping. Bytes uses the D32 target byte rule
including metadata reads. In each pair the second method moves tests
containing dateutil in their ID first using a stable partition within
each worker. No failure labels enter placement or ordering. Run seven
blocks shuffled from that order with seed 2067.

Compare bytes_first against every control by paired detection ratio,
range and wins. Require four wins and 5% lower paired median detection
time against all controls to favor it. Report robust_first versus
median_first and protocol_beam_first separately, plus planning, full
wall and scratch costs. Charge the archived three-run calibration and
measured archive load and reconstruction once for history methods.
The harness also reads that archive to validate every method, a shared
verification input excluded from the byte methods' costs. This is
worker feedback latency with jobs finishing all tests.

## Results

[All 56 jobs](REPLAY_RESULTS.md) ran all 2,848 items and reproduced
exactly the three expected failures. Byte placement with dependency
priority reported the first failure in a median 843 ms versus 1,235 ms
for individual hybrid, a paired median 1.463× speedup. With the same
priority rule on hybrid the ratio fell to 1.202×. Against robust with
priority the ratio was just 1.011×, below the adoption threshold.
These warm comparisons include preparation and worker planning.

Robust without priority finished the entire suite fastest at 1,405 ms,
but took 1,148 ms to detect failure. Moving dependency matches first
cut that to 855 ms. The byte method avoided 9.83 s of calibration
and 9.41 ms loading and reconstructing the archived history. That
archive also contains validation data, so its load is conservative.
Its timings came from previous runs on the same machine. Paying the
whole cost is appropriate only when no prior jobs are available.

D33 established these failures before this replay. The changed
dependency appears literally in two failing IDs. A dependency change
with no such naming signal could behave differently. These results
measure local pytest reports and exclude hosted queueing and delivery.

## Reproduction

Use the [D33 pinned environment](DATEUTIL.md) and a fresh output path.
The last command checks the committed archive offline.

```sh
build/d33-env/bin/python -m research.shards.large.replay build/replay-local.json
python3 -m research.shards.large.replay_report build/replay-local.json
python3 -m research.shards.large.replay_report | diff - research/shards/large/REPLAY_RESULTS.md
```
