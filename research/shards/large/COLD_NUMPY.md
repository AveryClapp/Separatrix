# D44 · cold proxy transfer to NumPy

Freeze before testing D43R's exploratory blend in new suites. Use the
D36 environments, NumPy 2.2.5 → 2.3.1, and these files in order
under FOLDER/tests/test_NAME.py.

* ma — arrayobject core deprecations extras mrecords old_ma regression subclassing
* polynomial — chebyshev classes hermite hermite_e laguerre legendre
  polynomial polyutils printing symbol
* fft — helper pocketfft
* linalg — deprecations linalg regression

Keep D43R policies, cost accounting and validation. Swap blend and
minimax in the starting order so blend is the candidate. Shuffle seven
blocks with seed 2069. Require four wins and at least 5% lower paired
median wall against each unprofiled alternative to favor blend from
scratch. Compare warm against individual hybrid and robust. No known
failures are designated. Keep all upstream skips and abort on drift.

## D44 aborted and D44R amendment

The unmodified 2.2.5 serial reference passed. Byte calibration then
failed test_fromtextfile_delimitor in ma/tests/test_deprecations.py.
That test calls np.ma.mrecords without importing the submodule.
Collecting test_mrecords.py imports it in a full run. A worker collecting
only a subset can lose this side effect. Both wheel versions have that
dependency.

Before any target execution, restart with fresh output. Keep both
serial references unchanged. Explicitly import numpy.ma.mrecords on
every parallel worker, including the calibration and full-collection
controls. Charge this setup in worker elapsed time. Preserve all tests,
upstream assertions, full phase comparisons and the original decision
rule. No aborted measurements enter the new analysis. This manually
specified prerequisite limits generalization to unfamiliar suites.
