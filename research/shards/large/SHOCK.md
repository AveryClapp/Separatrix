# D39 · one historical run and a bounded slowdown

Freeze before collecting either release. D38's three calibration runs
made timing-based placement expensive. Can one observation suffice if
we explicitly hedge against an outlier?

Use the D38 environments, seeds for upstream tests, three workers,
validation rules, and timing boundaries on previously unused sklearn
files. In order, under each package's tests directory, use test_NAME.py.

* feature_selection — base, chi2, feature_select, from_model, mutual_info,
  rfe, sequential, variance_threshold
* impute — base, common, impute, knn
* compose — column_transformer, target

Start from whole-file LPT on the first source job. Use D36's greedy
replica edits, including its collection penalty and cyclic splits.
For each worker add its single largest assigned item time to its load
before computing the maximum. This is the exact worst makespan for
one arbitrary item taking up to twice its observed duration, assuming
fixed other costs. It is a stress model with no fitted probabilities.
Compare against the identical one-job search without the extra term
(single), three-job selective, LPT, protocol beam, individual median
hybrid, bytes and cyclic. Use the D36 order for its six controls, then single then shock, before
shuffling with seed 2064. Seven blocks. Favor shock only with at least
four wins and at least 5% lower paired median wall against each control.

Use 1.7.1 history only to predict 1.7.2. Charge the full shared history
load and reconstruction on first use even for one-job methods. Add the
first source job for those methods from scratch and all three for other
history methods. No calibration for bytes or cyclic. Keep the serial
references separate. Keep upstream skips and abort on unexpected results.
No historical failure is designated here.

## Observations

[All 56 target jobs](SHOCK_RESULTS.md) passed the verdict and coverage
checks. Of 952 target IDs, 11 were new and 941 matched the source.
Two source IDs disappeared. This is a local three-worker benchmark of
14 files, with 168 skips or expected failures on the target.

Shock beat individual median hybrid in every block with a median
paired speedup of 1.126×. It missed the adoption threshold. The
paired gain over single was only 1.017× and protocol beam beat shock
in five blocks. Beam had the lowest median warm wall at 5.44 s.
One historical job cut calibration from 18.48 s to 6.13 s. Single
and three-job selective differed by only 5 ms in median warm wall.
Cyclic won from scratch at 6.32 s. At constant paired median savings,
single would repay its cost in eight runs versus cyclic, shock in
nine and beam in 21. These projections assume unchanged history and
worker conditions. Small estimated savings make the counts unstable.

One exploratory observation suggests a better cost model. The RFE
parallelism test took 55–60 ms under cyclic and beam, versus 993–1086 ms
under the other six schedules. Only those first two schedules ran a
mutual information parallelism test earlier on the same worker.
Reusing a joblib process pool could explain this difference. A controlled
placement experiment should separate reuse from contention and check
total worker wall, since starting a pool can shift cost to an earlier
item. The one-item stress model assumes fixed costs elsewhere.

## Reproduction

Use the isolated wheel environments in [D38](SKLEARN.md) and a fresh
output directory. The second command reads the first run's history.
Omit the report argument to audit the committed archive.

```sh
build/sk-1.7.1/bin/python -m research.shards.large.shock build/d39-local
build/sk-1.7.2/bin/python -m research.shards.large.shock build/d39-local
python3 -m research.shards.large.shock_report build/d39-local
python3 -m research.shards.large.shock_report | diff - research/shards/large/SHOCK_RESULTS.md
python3 -m unittest research.shards.test_sharding
```
