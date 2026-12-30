# D24 · SciPy backend labels

Exploratory follow-up on the same release pair after D23 revealed heavy
ID churn. Reuse the three archived SciPy source profiles and serial target
verdict oracle. Use fresh target jobs, preserving D23 timing and checks.

Compare exact-name hybrid to hybrid and protocol-aware scenario scheduling
with a restricted fallback. Reserve exact matches first. For unmatched
IDs, remove one leading NumPy backend parameter from the final pytest
parameter list, preserving file, class, function and remaining parameters.
Transfer timing only if exactly one unmatched target proposes the source
and it exists and is unused. Keep the same per-profile median fallback for
everything else. Never change execution IDs or use aliases for verdicts.

Seven randomized blocks with seed 2049. Report paired wall ratios, ranges
and wins for matched hybrid versus original and matched scenario versus
both hybrids. Require at least four wins and 5% lower paired median wall
against matched hybrid to credit the scenario planner. This is a repeat
on a known target with a source-only timing model.
