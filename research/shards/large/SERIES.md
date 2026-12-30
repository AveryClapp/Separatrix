# D32 · independent transfer to pandas Series

Freeze before profiling a new set of pandas components. Reuse the D30
versions and environments, D25R seeding, D30 protocol observations,
three workers, checks, exact IDs, timing boundaries and separate serial
target verification. Run tests/series/methods/test_NAME.py for these
names, in order.

```
align astype clip compare convert_dtypes describe diff drop dropna fillna
interpolate isin map nlargest quantile rank reindex replace sort_index sort_values
```

Compare five methods on seven target blocks shuffled with seed 2057.

* Cyclic assigns items round robin with full collection and no profile.
* Bytes assigns intact files by descending target file byte size to the
  lightest worker, ties by manifest order and worker index. Charge
  filesystem metadata reads in planning. No source timings.
* Median is full-collection individual hybrid on protocol medians.
* Point uses the D31 beam with a single vector of per-item medians,
  then individual median placement within replicated files. Include
  computing the median vector in routing time.
* Protocol beam is the unchanged D31 multi-observation rule.

The routed policies share the 50 microsecond collection model and
width 32. Report warm paired ratios, ranges, wins, process costs,
collected entries and cold times including all three source runs for
profiled arms. Require four wins and at least 5% lower paired median
wall against every control to favor protocol beam. The point control
tests whether keeping separate scenarios improves on median estimates
with the same search. No failures are designated. Reject unexpected
outcomes and retain upstream skips.

## D32 aborted and D32R amendment

The initial 2.3.2 calibration aborted on three timezone failures with
python-dateutil 4.0.0. Two test_describe_with_tz cases for US/Pacific
and Asia/Singapore and test_fillna_datetime64_with_timezone_tzinfo
failed. No timing from that run enters the benchmark. Before collecting
any target timing, repeat the whole panel in fresh environments with
python-dateutil 2.9.0.post0 and its dependency six 1.17.0. Retain all
tests and assertions. Isolate the working directory of every process
since the wheel's pytest configuration writes a relative XML report.
All other settings and decision criteria remain frozen.
