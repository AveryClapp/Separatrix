# D25 · plan inside each pytest worker

Freeze before profiling previously unused SciPy FFT suites. D24 spent
about 1.2 seconds in a standalone collection before launching three
workers that each collected the same tests. Instead, let each worker
compute the same deterministic placement from its own collection and
the shared source timing file, then select its own shard. Account for
three planner invocations and reading and writing timing data. Reject
any disagreement in IDs, selected order or outcomes.

Use fft/tests/test_basic.py and fft/tests/test_real_transforms.py together
in the D23 environments. Follow the D23 three serial source profiles,
target oracle, version pins, thread limits and cold accounting. Retain
all upstream skips. Abort on unexpected failures. These are release
suites without a designated historical failing test.

Seven blocks shuffled with seed 2050. Compare D24 standalone collection
plus matched hybrid, inline exact-name hybrid, inline matched hybrid,
and inline matched protocol scenario. Primary comparison is standalone
versus inline matched hybrid. Secondary comparisons on the same inline
architecture isolate the D24 timing aliases and the scenario policy.
Require at least four wins and 5% lower paired median warm wall to
favor a change. Report ranges, cold wall and phase costs. Scope any
recommendation to this panel.
