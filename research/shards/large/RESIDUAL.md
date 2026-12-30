# D63–64 · uncertainty outside test phases

Freeze two unseen panels before timing. D61–62 found substantial
protocol time outside setup, call and teardown. Use the first prior
job to forecast each test as phase time plus a common multiplier
on the remaining protocol time (clamped at zero). Let that multiplier
vary from one half to three halves. No skip labels or target durations
enter the planner.

Evaluate intact placement and each possible single shared file.
For each candidate, assign private files by descending nominal
protocol sum plus 50 µs per item for collection to the lightest
worker, breaking ties in manifest and worker order. Charge that
collection cost on all three workers for the shared file. Score
each scenario by maximum private load including collection or
one third of total work including replicated collection, whichever
is higher. Subtract one third of the corresponding total without
replication. Minimize the worst excess. The excess is a maximum of
affine functions of the multiplier, so its maximum occurs at an
endpoint. This bounds the model only. Actual batches are indivisible.
Prefer no replication on ties then manifest order. Use D52's novelty
queue with the first prior protocol observation for shared work.

Use [D52](RESERVE.md) execution checks, three isolated workers,
individual seeding, exact serial references, phase, ownership and
claim validation. Keep all upstream skips and stop on unexpected
failures. Neither panel has a designated regression. Use D36's six
controls followed by reserve_one, lpt_one (intact first protocol),
phase (multiplier zero for scoring and placement), nominal (one),
and interval (both endpoints). Charge one source job for the last
five methods, three for the other profiled methods. Include full
history reconstruction on first use. Shuffle seven blocks. Require
four wins and at least 5% lower paired median warm wall against
every control on each panel before favoring interval. Report scratch
separately. No tuning between panels.

* D63 pandas 2.3.2 → 2.3.3, D32R pins, seed 2088. Use all test_*.py
  recursively under tests/groupby in lexicographic order excluding
  test_numba.py and the twelve files in the original D30 panel.
* D64 NumPy 2.3.1 → 2.3.2, D22 pins otherwise, seed 2089.
  Use _core/tests/test_NAME.py in this order. array_coercion,
  array_interface, arrayobject, casting_floatingpoint_errors,
  casting_unittests, conversion_utils, datetime, defchararray,
  einsum, errstate, function_base, getlimits, half, indexerrors,
  indexing, item_selection, longdouble, nditer, numerictypes,
  overrides, records, scalar_ctors, scalarprint, shape_base,
  stringdtype, strings, ufunc, umath_complex, unicode.

## Reproduction

Use the [D32R environment](SERIES.md) for pandas and the pinned
requirements with the indicated NumPy versions for core. From the
repository root use fresh result paths. The serial references are
validation controls. The median row is individual hybrid. All worker
planning, queue claims, teardown and validation are charged.

```sh
for v in 2.3.2 2.3.3; do
  build/series-$v/bin/python -m research.shards.large.residual groupby build/residual-groupby || exit 1
done
for v in 2.3.1 2.3.2; do
  uv venv --python 3.12.16 "build/core-$v"
  sed "s/numpy==2.2.5/numpy==$v/" research/shards/large/requirements.txt > "build/core-$v.txt"
  uv pip install --python "build/core-$v/bin/python" -r "build/core-$v.txt"
  build/core-$v/bin/python -m research.shards.large.residual core build/residual-core || exit 1
done
for panel in groupby core; do
  python3 -m research.shards.large.residual_report "$panel" "build/residual-$panel"
  python3 -m research.shards.large.residual_report "$panel" | diff - "research/shards/large/RESIDUAL_$(echo "$panel" | tr a-z A-Z).md"
done
```

Phase uses no residual for routing but, like nominal and interval,
keeps protocol ordering inside shared queues. The comparison isolates
file placement. The queue can change discontinuously when route scores
are close. The one-job methods pay for loading the combined history
archive even though only its first observation informs decisions.

## D63 result

[All 77 groupby jobs](RESIDUAL_GROUPBY.md) preserved 18,579 items
including 79 skips or expected failures. IDs were stable across the
two releases. Those 79 items alone accounted for 3.71 s outside test
phases per prior job, summed across workers.

Interval won all seven blocks against warm individual hybrid at
1.070×. It collected 20,105 entries versus 55,737 for hybrid,
taking 7.195 s including 4.03 ms for routing. Compared with nominal,
17 files changed worker sets. Interval shared test_transform.py
instead of a single-item file. It beat nominal in only three blocks
and selective replication in two. The adoption criterion failed.

Selective was fastest warm at 7.096 s but took 30.612 s from scratch.
Interval required one calibration and took 14.947 s from scratch.
Cyclic had the best scratch median at 7.906 s. This panel supports
reducing duplicate collection on warm jobs. It provides little
evidence for the added uncertainty model over nominal placement.

## D64R environment amendment

D64 stopped during the 2.3.1 serial reference. The C extension fixture
in test_array_interface.py::test_cstruct requires Meson, which was
missing. The run ended with 9,499 passes, 24 skips, 17 expected
failures and one setup error before any calibration or target timing.
For D64R keep all tests and settings, supply Meson from a separate
environment and rerun in a fresh directory. The fixture build is
charged on every invocation. Run these commands before the NumPy
loop above with a working C compiler and Ninja (1.13.2 here).

```sh
uv venv --python 3.12.16 build/d64-tools
uv pip install --python build/d64-tools/bin/python meson==1.8.3
export PATH="$PWD/build/d64-tools/bin:$PATH"
```

## D64R result

[All 77 NumPy jobs](RESIDUAL_CORE.md) matched 9,555 items, including
41 skips or expected failures and 14 IDs absent on 2.3.1. Interval
beat warm individual hybrid 7/7 at 1.015×. It lost to one-profile
whole-file LPT in all seven blocks, taking 3.616 s versus 3.080 s.
Cyclic won from scratch at 4.104 s. The adoption criterion failed.

Interval and nominal chose identical routes. Their shared file
contained only test_cstruct. The C extension fixture therefore ran
last on its worker in all seven interval jobs. In all seven lpt_one
jobs it ran first. Median process spread was 934 ms versus 52 ms.
The model treats shared work as divisible even when an entire
compile must finish on one worker. That suggests a missing bound.

## D65 · indivisible work replay

Freeze before replaying the known D64R panel. Keep environments,
independent references, calibration, verdict checks, timing rules and
all eleven controls unchanged. Append indivisible before shuffling
seven blocks with seed 2090. This policy adds one term to interval's
maximum for each endpoint. The largest shared item cannot finish
before the earliest private worker finishes its assigned work and
collection plus the duration of that item. Use that sum as another
lower bound before subtracting the scenario average. Compute the
largest item separately at each endpoint. No fixture labels or
target measurements enter the policy. Require four wins and 5%
lower paired median warm wall against interval and lpt_one to
favor the change on this panel. This diagnostic cannot establish
transfer. Use panel name compile with the D64R commands.

## D65 result

[All 84 jobs](RESIDUAL_COMPILE.md) preserved the 9,555-item reference.
With the new bound, test_einsum.py entered the shared queue and the
native build ran first on its worker in seven of seven blocks.
Median worker process spread fell from 936 to 39 ms. Compilation
itself took longer within the test phases (1,169 versus 985 ms),
but the job finished sooner. Other file assignments changed too.

The candidate took 3.154 s including 3.35 ms routing, beating
interval 7/7 at 1.161× and individual hybrid 7/7 at 1.176×.
One-profile whole-file LPT took 3.114 s and beat the candidate in
five blocks. The criterion failed. The new bound addresses the
single-item scheduling mistake on this known panel. It has yet to
justify sharing over simpler whole-file placement. Cyclic still won
from scratch at 4.139 s versus 7.223 s including calibration for
the candidate.
