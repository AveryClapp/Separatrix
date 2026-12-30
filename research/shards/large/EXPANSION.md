# D59 · estimate parameter expansion before collection

D58 shared three files when one contained over half the tests.
Freeze a cold alternative on an unseen pandas panel. Estimate a
file's item count from Python syntax alone. Count top-level test_
functions and methods of Test classes. Multiply stacked function and
class parametrize lengths for literal lists and tuples. Use two
for each unresolved parametrize and floor the file total at one.
Do not execute expressions. This misses generated tests, inherited
methods and parameterized fixtures.

Average the normalized expansion estimate and the D55 blend with
equal weight. Use this score for whole-file LPT (expanded). For
budget, move the highest scoring file to a shared queue, then
add files in descending score order until the next would exceed
one third of estimated total items or three files are shared.
Always allow the first, preserve at least three private files,
and break ties in manifest order. Place remaining files using
the original scores. Use D55 FIFO batches of eight. The one-third
budget limits predicted extra collection to two thirds of a panel
when the first file fits. Both rules pay for parsing and compression.
Neither uses target IDs or prior runs to make decisions.

Use D32R environments, pandas 2.3.2 → 2.3.3, with all test_*.py
files recursively in tests/arrays/datetimes, tests/arrays/period,
tests/arrays/timedeltas, tests/tseries and tests/tslibs sorted by
relative path. Exclude the five files importing Hypothesis or
referencing datapath before measurement (test_offsets_properties,
test_custom_business_day, test_ticks, test_ccalendar and test_parsing).
Keep all upstream skips, serial references, seeding, isolated workers,
phase and ownership checks from [D55](SLACK.md). No designated
failures. Abort on unexpected results. Use D58 controls in order
followed by expanded and budget, seven shuffled blocks with seed 2084.
Require four wins and at least 5% lower paired median wall against
every history-free control to favor budget. Report warm individual
hybrid separately and compare estimated and actual shared fractions.

## D59R amendment

D59 aborted during source calibration. The serial reference contained
6,629 items but tests/arrays/period/test_arrow_compat.py calls
pytest.importorskip("pyarrow") at module scope in these environments.
It contributed zero IDs and the file router rejected the missing
group. Remove only that uncollected module before a fresh run on
49 files. Retain all per-item skips and all other checks. No target
measurements were made. Keep the model, seed and criteria fixed.
