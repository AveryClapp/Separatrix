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
