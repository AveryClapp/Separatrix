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
