# D133–134 · when is importing a compiled file worth the restore?

D129 used 733 files on the full live arm. Validation and linking
took 454 ms at the median. The largest-first arm admitted just
79 files and spent 43 ms. Worker presence did not distinguish the
two half-budget selectors on that panel.

## Estimator frozen on D129

Fit a local model on each D129 block, using only the increment
from largest-first to full on live dispatch. Divide incremental
restore ns by additional files to obtain c. Divide the reduction
in job wall excluding restore by additional bytes to obtain b.
The proxy for incremental benefit of a file of size s is bs − c.
If either estimate is nonpositive, reject the fit. Take the maximum
of c/b over all seven blocks and admit only files strictly above
it. The sign is then positive for every training block and every
convex mixture of those fitted coefficients. This is a bound on
a linear surrogate. It ignores interactions, cache misses and
which worker reaches the file first. It does not bound actual wall.

Test unchanged on the D130 NetworkX and D131 numerical panels,
with no access to either panel's results when choosing the rule.
No cap applies to this follow-up. Report admitted bytes. Reuse
the D129–132 experiment and checks, adding a three-thread validation
and linking variant that splits the candidate list round-robin.
All restore threads must finish before the three test workers
launch. Use both serial and threaded versions of full and threshold,
plus serial largest-first, live without reuse and hybrid full.
Use seven fresh paired blocks, seeds 7112 and 7113.

Require at least four wins and 5% paired median target savings
for the threshold versus serial full on both panels and at most
2% regression versus largest-first. Separately require four wins
and 5% savings for threaded full versus serial full. Compare
threaded threshold against threaded full without selecting a new
cutoff from these results. Report all arms even if the rule fails.
