# D50 · preserving parameter families in the online queue

Freeze before a fresh replay on D49's known 25-file scikit-learn
panel. D49 exposed three slow parallel cross-validation cases under
novelty. Register those scoring parameterizations of
test_classification_metric_division_by_zero_nan_validation as a
mechanism check. Compare worker counts and their combined phase time
within each block. Also measure all unmatched phase time and full wall.
The scheduler never receives these names.

Keep D49 environments, historical jobs, isolation, serial references,
full verdict checks, three workers, fixture boundaries and accounting.
No failure is designated. Change one thing in the novelty queue.
Group consecutive unmatched tests sharing the ID prefix before the
first opening square bracket, including file and class. Cap at eight
cases to bound the number claimed together. Keep the same flattened
order and the same batches of matched tests. This trades off duplicated
setup against the risk that a family contains many expensive cases.

Use the D36 six controls then D40 pool, FIFO, novelty and family.
Shuffle each of seven blocks from this order with seed 2075. Compare
paired warm wall, wins and ranges against all controls. Require four
wins and 5% lower paired median wall against each to favor family.
Report first use and scratch including one calibration for novelty
and family, none for cyclic, bytes and FIFO. Keep any negative result.

## Transfer registered in advance

Repeat the same policy without changes on the D47 SciPy manifest with
SciPy 1.16.0 → 1.17.0 and NumPy 2.3.1 fixed. Use D23's other package
pins. Omit the scikit-learn-specific pool arm and mechanism check.
Use seed 2076, the remaining methods in the same order and the same
adoption rule. Do not tune the family cap after observing the replay.

## D50 results

[All 70 scikit-learn jobs](FAMILY_RESULTS.md) matched the 3,851-item
reference. The intervention put the three scoring cases on one worker
instead of three in every block. Their combined phase time fell by
a paired median 2.48 s. The effect on full wall was much smaller.
Family won five blocks against novelty at 1.014× and lost every block
to hybrid. D40 pool won warm at 8.49 s. FIFO won from scratch at
8.96 s. Family charged one prior job of 8.82 s.

Matched tests took a paired median 2.23 s more summed phase time under
family. Two RFE cases each grew by about a second in an exploratory
breakdown. This is consistent with postponing process initialization
until later tests on other workers. These timings cannot distinguish
pool creation from contention. Summed phase time counts concurrent
work, and separate medians need not add up. No production change is
warranted by these results.

### D50 reproduction

Use the [D49 environments](QUEUE_SKLEARN.md) on one POSIX host.
Use a fresh directory. As in D48 the offline audit reconstructs every
queue and verifies each worker's recorded claims and test order.

```sh
build/queue-1.8.0/bin/python -m research.shards.large.family sklearn build/family-sk
build/queue-1.9.0/bin/python -m research.shards.large.family sklearn build/family-sk
python3 -m research.shards.large.family_report sklearn build/family-sk
python3 -m research.shards.large.family_report sklearn | diff - research/shards/large/FAMILY_RESULTS.md
```

## D51 results

[All 63 SciPy jobs](FAMILY_SCIPY_RESULTS.md) preserved the independent
reference for 2,221 tests including 17 skips or expected failures.
There were 353 unmatched IDs. Family won three of seven blocks against
hybrid and three against novelty. It missed the adoption criterion.

The family queue cut claims from 640 to 445 and finished workers within
a median 9 ms of one another. Whole-file LPT still won warm at 5.22 s
versus 5.86 s for family. A likely source of the difference is redundant
collection. Family collected 6,663 entries versus LPT's 2,221. On the
longest worker, time outside measured phases and planning was 1.31 s
versus 0.63 s. That residual includes imports and other pytest overhead.
It does not isolate collection. LPT needed 22.33 s of calibration.
Cyclic won from scratch at 6.71 s.

### D51 reproduction

Use fresh environments and a fresh output directory on one POSIX host.
Both environments pin NumPy to 2.3.1. The final command verifies the
committed data without running SciPy.

```sh
for v in 1.16.0 1.17.0; do
  uv venv --python 3.12.16 "build/family-$v"
  sed "s/numpy==2.2.5/numpy==2.3.1/;s/scipy==1.15.2/scipy==$v/" research/shards/large/requirements.txt > "build/family-$v.txt"
  uv pip install --python "build/family-$v/bin/python" -r "build/family-$v.txt"
  "build/family-$v/bin/python" -m research.shards.large.family scipy build/family-sci
done
python3 -m research.shards.large.family_report scipy build/family-sci
python3 -m research.shards.large.family_report scipy | diff - research/shards/large/FAMILY_SCIPY_RESULTS.md
```
