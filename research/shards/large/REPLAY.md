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
