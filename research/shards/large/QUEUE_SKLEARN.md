# D49 · online queue transfer to scikit-learn

Freeze before measuring scikit-learn 1.8.0 → 1.9.0. Transfer D48
from SciPy to the D40 25-file manifest on a new target wheel.
Keep D40 environments except scikit-learn versions and pin narwhals
2.31.0 for both. Keep the upstream global seed, per-ID legacy seeding,
isolated worker directories, three processes, independent references,
full phase checks and D48 timing boundaries. No failures designated.
Abort on unexpected outcomes. Retain all skips.

Use the D48 policy order, inserting D40 robust then pool immediately
before FIFO. Pool groups the two D40 files by their original names.
Shuffle seven blocks from this order with seed 2074. Keep D48's
batch sizes, novelty ordering, historical costs, comparisons and
adoption criterion. Compare novelty against every control. Report
unmatched phase shares, worker process spreads and claims. The
question is whether any SciPy advantage transfers when initial
collection and nested parallel worker setup are important.

## Results

[All 84 jobs](QUEUE_SKLEARN_RESULTS.md) matched the 3,851 target
items including 981 skips or expected failures. Novelty lost every
block to individual hybrid. The respective medians were 9.93 and
9.05 s. D40's manually grouped placement won warm at 8.50 s.
File size won from scratch at 9.10 s. One calibration job cost 8.72 s.

The novelty queue nearly synchronized completion, with a median
31 ms worker duration spread. Yet summed phase time reached 23.03 s
versus 18.95 s with grouping. Claim operations took only 6.60 ms
summed across workers. Balancing finish times left the cost of
repeated setup unresolved.

Three new parameterizations of a classification test accounted for
about 3.52 s in summed item medians under novelty. Each runs parallel
cross-validation with two jobs. Under grouped placement only the first
case took over 900 ms and the others took about 17 ms each. Starting
a process pool on multiple workers could explain the difference.
This analysis selected the three largest unmatched costs after the
run. A controlled test should vary whether new parameterizations stay
together and measure both their cost and total job time.

## Reproduction

Use disposable isolated environments and a fresh results path on
one POSIX host. The final command audits the committed archive offline.

```sh
for v in 1.8.0 1.9.0; do
  uv venv --python 3.12.16 "build/queue-$v"
  uv pip install --python "build/queue-$v/bin/python" -r research/shards/large/requirements.txt "scikit-learn==$v" joblib==1.5.2 threadpoolctl==3.6.0 narwhals==2.31.0
  "build/queue-$v/bin/python" -m research.shards.large.queue_sklearn build/queue-transfer
done
python3 -m research.shards.large.queue_sklearn_report build/queue-transfer
python3 -m research.shards.large.queue_sklearn_report | diff - research/shards/large/QUEUE_SKLEARN_RESULTS.md
```
