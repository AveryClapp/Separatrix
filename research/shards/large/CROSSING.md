# D66–67 · uncertainty when the first worker changes

D65's indivisible bound helped on a known native build but lost to
one-profile whole-file LPT. Freeze two unseen SciPy suites before
timing. Keep D65 as a control. Its endpoint calculation can miss
an interior peak. The earliest worker time is a minimum of affine
functions and can rise then fall as the multiplier increases.

For crossing evaluate D65's score at both endpoints and every pairwise
intersection of private worker loads in the interval. Between crossings
the earliest worker is fixed, so its load plus the maximum shared
item duration is convex. The other bounds are convex too. Subtracting
the affine ideal average preserves convexity. Thus this finite check
is exact for the continuous model on each fixed route. Use integer
interpolation for work and rational comparison of scores. This is
a model of work before the first claim and indivisible item cost.
It does not model every queue event.

For refine add a competing whole-file route. Start at first-profile
LPT and make at most four best-improvement steps. Consider moving
one file to any other worker or swapping two files on different
workers. Keep three nonempty workers. Minimize worst excess over
the interval. On ties retain the current route then prefer moves
over swaps in manifest and worker order. Compare the improved
intact route with crossing and prefer intact on ties. Include
intact alone as a control named local. Charge all planning.

Use [D65's](RESIDUAL.md) timing and verdict rules, per-item seeds,
prior protocol jobs, serial references, isolated workers and claims.
No designated regressions. Preserve skips and abort on unexpected
failures. Use D65 methods in order followed by crossing, local and
refine. Charge one calibration for each new method. Compare seven
shuffled blocks and require four wins and 5% lower paired median
warm wall against every alternative to favor refine on each panel.
Use SciPy 1.16.0 → 1.17.0 and NumPy 2.3.1 with D51 pins. No tuning
between panels. Use FOLDER/tests/test_NAME.py in listed order.

* D66 signal, seed 2091. signal — array_tools bsplines cont2discrete
  dltisys fir_filter_design ltisys max_len_seq peak_finding result_type
  savitzky_golay short_time_fft spectral splines upfirdn waveforms
  wavelets windows.
* D67 matrices, seed 2092. sparse — arithmetic1d array_api common1d
  coo csc csr dok extract indexing1d matrix_io minmax1d spfuncs sputils.
  linalg — batch blas decomp_cholesky decomp_cossin decomp_ldl decomp_lu
  decomp_polar fblas matmul_toeplitz procrustes sketches solve_toeplitz
  solvers special_matrices.

## Reproduction

Use the [D51 environments](FAMILY.md#d51-reproduction) on one POSIX
host. Set panel to signal or matrices and use fresh output paths.
The final command reconstructs every placement and claim from the
archived evidence. Median denotes individual hybrid. Full history
loading is included on first use even for one-profile policies.
Separate serial references validate execution.

```sh
panel=signal
for v in 1.16.0 1.17.0; do
  build/family-$v/bin/python -m research.shards.large.residual "$panel" "build/crossing-$panel" || exit 1
done
python3 -m research.shards.large.residual_report "$panel" "build/crossing-$panel"
python3 -m research.shards.large.residual_report "$panel" | diff - "research/shards/large/RESIDUAL_$(echo "$panel" | tr a-z A-Z).md"
```

## D66R amendment

D66 stopped in the second target block on a phase verdict mismatch.
No D66 timing comparison is retained. The harness reported no item ID,
so the exact mismatch is unknown. The only source cases marked expected
failure were in test_bsplines.py. Upstream explicitly marks these
strided filter cases flaky and the source reference included both
expected failures and unexpected passes. For D66R remove that whole
file from both releases before a fresh run. Keep the other sixteen
files, the seed, the algorithms and all strict checks. This is a
narrower panel and does not establish reproducibility of the excluded
file. Include the first mismatched ID and phases in future errors.

## D66R result

[All 105 jobs](RESIDUAL_SIGNAL.md) passed all 1,162 cases.
The target added 103 IDs and removed 65. Refine beat warm individual
hybrid in all seven blocks at 1.094× but lost to one-profile whole-file
LPT in four. The criterion failed.

Checking crossings changed five file assignments relative to the
endpoint rule. Crossing won only three blocks against that rule.
Local search retained the initial whole-file map. Refine picked
crossing. Indivisible had the best warm median at 1.593 s. Cyclic
won from scratch at 1.766 s versus 3.123 s for refine including
one prior job. On refine's slowest worker the median residual
outside measured phases and planning was 1.188 s, against 406 ms
of phases. Process costs merit a separate experiment.

## D68 · process reuse with identical file ownership

D66R spent more time outside test phases than inside. Freeze a
paired diagnostic using signal followed by matrices, subject to a
complete D67 archive. Replay both suites sequentially with three
fresh workers per suite, then compare one invocation of three
workers collecting both. Keep stdout and pytest behavior, seeding
and upstream tests unchanged. Run fresh separate and combined serial
references and require exact ID and phase equality against each
other and D66R and D67. Abort on drift. No failure is designated.

Use the D66R and D67 source archives from 1.16.0, concatenating
same-index profile vectors for combined methods. Measure loading
and reconstruction, including the archive's validation rows, once
for first use. Charge both original first jobs from scratch for
one-profile methods and all six jobs for individual hybrid and LPT.
Exclude separate serial controls. Use SciPy 1.17.0 as the target.

Shuffle seven blocks with seed 2093. Start with split cyclic,
split median (individual hybrid), split lpt_one, then combined cyclic,
median, lpt_one, lpt, fixed and refine. Fixed routes files separately
using lpt_one and unites the two maps without reassignment. Require
identical worker ownership to split lpt_one. The fixed comparison
isolates the effect of running fewer processes including changes in
process-local state. Combined lpt_one allows rebalancing. Charge full
wall including setup and validation. Compare fixed to split lpt_one
and each combined policy to its split counterpart where available.
Require four wins and 5% lower paired median warm wall for fixed
versus split lpt_one to support reuse here. Compare refine to combined
controls separately. This is a known-suite scheduling experiment with
a fixed three-worker ceiling. It cannot establish isolation for other
suites or speedups over six concurrently available workers.

## D67 result

[All 105 matrix jobs](RESIDUAL_MATRICES.md) preserved 3,121 cases
including 282 skips or expected failures. The target added 312 IDs
and removed 74. Refine beat individual hybrid 7/7 at 1.203× but
lost all seven blocks to reserve_one. That earlier method won warm
at 1.833 s. Bytes won from scratch at 2.024 s versus 4.536 s for
refine including calibration. The adoption criterion failed.

Local search changed eight files and beat lpt_one in five blocks
at 1.045×. Refine chose the same shared map as crossing, losing to
local in five blocks. Checking the interior changed no routes here.
These panels do not justify adopting the more expensive selector.

## D69 · transfer process reuse to pandas

Before inspecting D68 results, freeze a second application of the
same design to [D55 arrays followed by D56 windows](SLACK.md).
Use the same nine methods, calibration rules, checks and threshold
with seed 2094. Use their archived 2.3.2 profiles and test on 2.3.3
with D32R pins. This panel has more items and different startup costs.
Both panels use previously measured suites. Neither has designated
regressions. Mixing these suites is experimental and requires that
every independent and combined verdict agree.

## D68 result

[All 63 comparisons](COMBINED_SCIPY.md) preserved 4,283 items including
282 skips or expected failures. The fixed map reduced median warm
wall from 3.572 s to 2.663 s. It beat split lpt_one 7/7 at a paired
median 1.358×, meeting the criterion. Median residual on the critical
workers fell from 2.473 s to 1.373 s while their measured phase sum
rose from 1.081 s to 1.282 s. The residual includes more than startup,
so the difference cannot all be attributed to imports.

Combined refine took 2.651 s and beat combined individual hybrid
7/7 at 1.153×. It beat fixed in only three blocks. Combining cyclic
also won all seven blocks over split cyclic at 1.358× and was fastest
from scratch at 3.052 s. Here process reuse was the more consistent
improvement. No calibration is required for cyclic.

### D68–69 reproduction

Use the D51 SciPy target environment or D32R pandas target environment
with the archived panels in this checkout. Select scipy or pandas
and set the interpreter accordingly. The last command is offline.

```sh
project=scipy
python=build/family-1.17.0/bin/python
# For pandas use project=pandas and python=build/series-2.3.3/bin/python
"$python" -m research.shards.large.combined "$project" "build/combined-$project.json"
python3 -m research.shards.large.combined_report "$project" "build/combined-$project.json"
python3 -m research.shards.large.combined_report "$project" | diff - "research/shards/large/COMBINED_$(echo "$project" | tr a-z A-Z).md"
```

## D69 result

[All 63 comparisons](COMBINED_PANDAS.md) preserved 15,853 cases
including 182 skips or expected failures. Fixed reduced warm wall
from 4.973 to 4.571 s with identical ownership, winning six blocks
at 1.082×. This met the criterion but varied widely (0.717–1.549×).
Combined cyclic won from scratch at 5.524 s and improved only 1.015×
over split cyclic. The benefit depends on the policy and suite.

Combined refine beat combined individual hybrid 7/7 at 1.117× but
lost every block to both fixed and combined lpt_one. The latter
won warm at 4.552 s. Refine spent 222 ms in preparation on 82 files,
compared with 4.8 ms for lpt_one. The local search repeatedly
reconstructs whole maps and worker loads for each pair of files.
