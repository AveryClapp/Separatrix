# D36 · simulating replica assignments before collection

Freeze before profiling previously unused NumPy lib components. Transfer
from NumPy 2.2.5 to 2.3.1, D22 requirements with only numpy changed.
Use these files under lib/tests/test_NAME.py in manifest order.

```
array_utils arraypad arraysetops arrayterator function_base histograms
index_tricks mixins nanfunctions packbits polynomial recfunctions
shape_base stride_tricks twodim_base type_check ufunclike
```

Follow D34 with three prior parallel byte-sharded jobs, full protocol
timing vectors, three workers, per-item legacy NumPy seeds and separate
verification references. No historical failure is designated. Preserve
upstream skips. Reject changed order, incomplete coverage, worker
disagreement or any unexpected phase outcome.

D35 found that whole-file scheduling beat extensive replication. D36
allows selective replication without predicting equal work per replica.
Start with D35 whole-file LPT. For every file and each of seven nonempty
worker subsets, predict the exact round-robin assignment within that file
using source collection order. Charge 50 microseconds per item collected
per replica and the observed full protocol durations of assigned items.
Score maps by the maximum modeled worker time across all three prior
jobs, then the number of collected entries. Take the best strictly
improving single-file change, tie-breaking by file position then subset
mask. Stop at a local optimum or after two passes worth of changes
(two times file count). Keep every worker active. Target workers receive
only file assignments and split the live items cyclically per file.

Compare full cyclic, byte assignment, full individual median hybrid,
whole-file LPT, D31 protocol beam and selective replication on seven
randomized blocks, seed 2061. Charge route computation, publishing,
worker planning, launch and verification. Report paired warm ratios,
ranges and wins, first use with loading and reconstruction, scratch
adding prior jobs and the separate oracle costs. Require at least four
wins and at least 5% lower paired median warm wall against every control
to recommend selective replication. This is a workload holdout within
a previously studied library.
