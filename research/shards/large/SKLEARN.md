# D38 · transfer beyond the scientific array suites

Freeze before measuring scikit-learn 1.7.1 and 1.7.2. Test whether D36
selective replication generalizes to a new project after D37's known
groupby panel. Use the D22 environment plus joblib 1.5.2,
threadpoolctl 3.6.0 and the appropriate scikit-learn wheel.

Use the following files in order under sklearn, with test_NAME.py names.

* preprocessing/tests — common, data, discretization, encoders,
  function_transformer, label, polynomial, target_encoder
* metrics/tests — classification, ranking, regression

Keep upstream skips, pytest configuration and parallel test behavior.
Set the upstream global random seed to 42. Apply D25R per-ID NumPy
seeding and D34 worker isolation. Use the three prior byte-sharded jobs,
separate verification reference for each release, fixed three workers,
and strict checks for ordered IDs and all phases. No failing revision
is designated. Abort on any unexpected outcome.

Repeat the unchanged D36 algorithms and accounting on seven new blocks,
seed 2063. Compare full cyclic, byte placement, full median hybrid,
whole-file LPT, protocol beam and selective replication. Compute routes
from prior observations only, except the byte arm which uses live file
sizes. Charge routing, profile I/O, execution and checks. Report paired
warm ratios, ranges, wins, first use and scratch time. Require four wins
and 5% lower median paired warm wall over every alternative to favor
selective replication. Compare protocol beam against median hybrid and
LPT as secondary endpoints. No changes after observing target outcomes.
