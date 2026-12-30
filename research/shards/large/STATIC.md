# D29 · can a simple file rule reproduce D28?

Exploratory ablation after observing the D28 route. Use the same
SciPy 1.16.2 files and D28 serial verification reference. This is a
known panel. Encode the observed split as a static manifest. Workers
zero and one collect filters, worker two collects interpolation and
morphology. Assign items cyclically within each file's workers.
No calibrated timings, source ID lists or serial collection are
provided to either cyclic control. The static manifest benefits from
human knowledge of the D28 outcome. Its creation cost is excluded.

Compare full cyclic, static cyclic and D28 routed hybrid in seven blocks
with seed 2054. Use the same per-ID seeding, checks and timing boundaries.
Charge routed hybrid for source reconstruction on first use and historical
jobs from scratch. Report paired warm ratios, ranges and wins. Require
at least 5% lower paired median and four wins over static cyclic to
recommend timing-based routing on this panel. No generalization claim.
