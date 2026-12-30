# D33 · dependency-change feedback on pandas Series

D32 exposed three timezone failures while calibrating pandas 2.3.2
with python-dateutil 4.0.0. Run a controlled compatibility replay using
the exact D32R source suite and pins including six. Change only
python-dateutil from 2.9.0.post0 to 4.0.0. Use D32R source profiles
and phase outcomes as the passing baseline. Require only the following
call outcomes to change to failed, with all other phases identical.

* TestSeriesDescribe.test_describe_with_tz for dateutil/US/Pacific
* TestSeriesDescribe.test_describe_with_tz for dateutil/Asia/Singapore
* TestSeriesFillNA.test_fillna_datetime64_with_timezone_tzinfo

Abort on any discrepancy. This is a known compatibility failure,
selected after seeing the IDs. No claim of blind failure prediction.
Compare full-collection median hybrid and the D31 protocol beam with
and without a stable partition on each worker. Prioritize node IDs
containing the changed dependency's import name, dateutil. No oracle
or timing from the failing job enters the planner. Keep all items,
seed each as in D32R, finish execution after failure and validate order.

Use seven randomized blocks with seed 2058. Measure first failed call
report within pytest relative to job start, plus full wall including
verification, profile preparation and planning. Report cold time adding
the source profiles. Compare paired ratios, ranges and wins. Require at
least 5% lower paired median detection time with four wins against each
policy's original order to favor the heuristic here. Worker detection
does not measure delivery to a developer or hosted CI.
