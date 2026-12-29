# D21 · transfer to Tenacity

Freeze before profiling this new project. Use jd/tenacity commit
b6201eceedfc719e996dcbc3f6c17f21011fb236 and its first parent
4a74682e0186b5f2d25906aa190cd639c705a958. Profile the parent with
its original tests three times. Replay tests/test_tenacity.py from
the fix against both source revisions. Expect the added
TestWaitConditions.test_wait_falsy_callable_is_called to fail only
against the parent. This known outcome is for validation only.
Use the D17 pytest eligibility rules. Abort on any verdict drift.

Use three workers, one task per eligible item and D20 hybrid placement.
Impute unseen items with the median predicted item duration. Compare
median durations in collection order, median durations with new IDs
first on their worker, and upper-envelope durations (maximum of three
parent observations for each item) with new IDs first. The envelope
minimizes exposure to observed slowdowns heuristically. It can overprice
isolated outliers. Keep setup estimates identical. Preserve remaining
order within each worker. Use one untimed-for-learning collection of
target IDs per job, charged equally to each arm. Never fit to target times.

Seven randomized blocks per revision, parent then repaired, seed 2046.
Include collection, planning, subprocess execution and report validation
in job wall, add serial parent calibration to each cold job. Measure
first failed pytest call report relative to job start on the parent.
Report paired medians and ranges. Require at least 5% lower median
paired wall and four wins on each revision against median with new IDs
first to favor the envelope. Evaluate new-first separately against
collection order on time to failure. No early stop or provider comparison.
