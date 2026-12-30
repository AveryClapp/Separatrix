# D37 · selective replication on a known imbalanced panel

D36 did not split a file. Inspecting earlier source profiles showed
that the D30 groupby panel would split test_groupby_dropna.py between
two workers. Freeze an exploratory replay before measuring new jobs.
The target and failure-free reference are known. This is a test of
the split mechanism, not a project or release holdout.

Use D30 pandas target, source full protocol durations and all worker,
order and phase checks. Compare D31 full protocol median hybrid, D31
protocol beam, whole-file protocol LPT and D36 selective. Seven fresh
blocks in seed 2062 order. Measure warm wall including publication,
planning, process launches and verification, with cold wall adding
D30 calibration. Report paired ranges and wins. Require at least four
wins and 5% lower paired median warm wall against each control to
favor selective scheduling. No post-hoc changes to maps or methods.
