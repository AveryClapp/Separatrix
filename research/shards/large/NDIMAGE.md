# D26 · timing transfer and the price of calibration

Freeze before collecting SciPy ndimage tests for filters, interpolation
and morphology. Use test_filters.py, test_interpolation.py and
test_morphology.py from the SciPy 1.15.2 and 1.16.0 wheels in the D23
environments. Retain D25R per-item seeding, serial verification reference,
three source observations, three inline workers and phase verdict checks.
Abort on unexpected failures. No historical failure is designated.

D25R showed a backend parameter moving from last to first. Extend the
D24 timing lookup by moving the leading numpy label to the end when
prefix removal alone finds no prior ID. Preserve exact matches first,
then the D24 one-to-one aliases, then accept only unique proposals for
unused source IDs. Aliases transfer timing only.

Seven blocks, seed 2051. Compare cyclic assignment by collection index
with no timing input, D24 matched hybrid, extended hybrid and extended
scenario energy using full protocol observations. Keep execution order
inside each worker. Charge each profiled method for publishing, reading
and planning in job wall and all three serial profiles in cold wall.
Cyclic assignment uses neither calibration nor the profile file.
Every method pays for full collection in each process.

Report paired warm wall ratios, ranges and wins. Require at least four
wins and at least 5% lower median paired wall against extended hybrid to
favor scenario scheduling. Separately compare the timing lookup extension
against matched hybrid and profiled scheduling against cyclic assignment.
Estimate amortization by dividing calibration by median paired wall savings
over cyclic and rounding up. No finite estimate for nonpositive savings.
This assumes unchanged warm costs and reusable profiles.

## Reproduction

Use the two environments from [D23](TRANSFER.md) on a disposable host
without credentials. Run from the repository root with a fresh output
directory. The first command saves profiles, the second runs the
independent serial verification reference and 28 measured jobs.
Each worker runs its assigned items in collection order. The parent
checks all assignments agree and verifies exact coverage and phase
outcomes against the reference. Historical aliases never control
test identity, inclusion or verdicts.

```sh
build/d23-old/bin/python -m research.shards.large.inline build/d26-local --ndimage
build/d23-new/bin/python -m research.shards.large.inline build/d26-local --ndimage
python3 -m research.shards.large.ndimage_report build/d26-local
```

Hybrid uses the median of phase sums. Energy uses all three timing
vectors including protocol overhead. Matched denotes D24 hybrid, and
extended denotes hybrid with the additional timing lookup. Cyclic sends
item i to worker i modulo three. Cold figures exclude installation and
the experimental verification reference. As in D25R, each worker runs
a fresh pytest process, including collection, and verifies its plan
through the parent. The shared timing file is local.

## Interpretation

[Results](CYCLIC.md) show much better timing coverage with backend
rotation. It recovered 4,718 additional names. Nevertheless, all three
profiled methods fell short of 5% median savings over cyclic. Scenario
lost four pairs to extended hybrid. Even the smallest estimated payback
was 331 jobs. Small paired differences make those counts unstable.
The worker residual alone was longer than the summed pytest phases on
the slowest worker in the median breakdown. The evidence favors trying
cyclic first on this suite when profiles would require dedicated runs.

```sh
python3 -m research.shards.large.ndimage_report | diff - research/shards/large/CYCLIC.md
python3 -m unittest research.shards.test_sharding
```
