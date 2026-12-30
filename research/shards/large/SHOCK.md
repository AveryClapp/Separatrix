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
