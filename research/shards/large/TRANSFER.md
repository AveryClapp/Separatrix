# D23 · transfer across numerical library releases

Freeze before collecting new timings. Repeat the D22 file panel with the
same Python and dependency pins except NumPy 2.3.1 and SciPy 1.16.0 on
the target. Calibrate from scratch on NumPy 2.2.5 and SciPy 1.15.2
with three serial processes per project. Time pytest's whole item protocol
around setup, call and teardown to include dispatch overhead. Retain
phase sums separately. Map source IDs to target by exact name and use
each observation's median for unseen items. Discard removed IDs.

Compare D22 individual hybrid on phase sums against scenario energy
on whole protocol times. This is a composite test of scheduling and
measurement. A gain would need an ablation before crediting either.
Both arms pay for all three source profiles when cold and a fresh target
collection for each timed job. Charge mapping, scheduling, worker launch,
execution and verification. All workers use D22's full collection.
Use one serial target execution solely as an independent outcome oracle,
report its cost separately and never use its durations in the planner.
Require matching IDs, order and phase outcomes, including upstream skips.
Reject unexpected failures. No known failing revision is used.

Seven randomized pairs per project, seed 2048, NumPy then SciPy.
Report paired hybrid / candidate ratios, ranges and wins. Require at least
5% lower paired median warm wall time and four wins on each project
to recommend a switch. Report cold times too. D22 motivated this test.
The held-out units are releases of the same components.
