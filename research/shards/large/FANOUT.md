# D181 · cold affinity on eight new scikit-learn files

Freeze a new panel after reading its test sources and before
measuring those files. Use scikit-learn 1.8.0 to 1.9.0 with
the installed D40 and D49 target environments respectively.
The files are disjoint from D179–180, selected to exercise
parallel jobs and include an apparent false positive. This is
a deliberately chosen stress case. The pattern under test was
chosen with access to these sources.

Use the following manifest in this order, relative to sklearn.

* neighbors/tests/test_kd_tree.py
* manifold/tests/test_mds.py
* cluster/tests/test_mean_shift.py
* covariance/tests/test_graphical_lasso.py
* neighbors/tests/test_ball_tree.py
* cluster/tests/test_affinity_propagation.py
* cluster/tests/test_dbscan.py
* covariance/tests/test_covariance.py

Generate independent serial phase references on both releases.
Run three byte-routed calibration jobs on the older release.
On the newer release run seven shuffled blocks, seed 10181.
Compare individual hybrid, static bytes, live bytes, D179 cold
grouping and a syntax-aware group. For the latter, parse calls
with a literal integer n_jobs greater than one. Exclude dynamic
expressions, serial requests and other text. Keep the group
in manifest order and all other files in decreasing byte order.
Charge parsing and profiles, run all cases and retain full
coverage, phase, worker, claim, seed and timing checks. No
designated failures. Require four wins and 5% paired median
warm savings against each of the first three arms and 2% against
cold grouping. Report scratch with calibration. The group is
only a scheduling hint and cannot establish actual reuse.

## Reproduction

Use [the D40 target installation](POOL.md) as the source
and [the D49 target](QUEUE_SKLEARN.md) for the newer release.
Start with an unused directory. The source writes its checked
historical profiles there. The target reads them only for
hybrid. The final command audits the included archive.

```sh
build/sk-1.8.0/bin/python -m research.shards.large.fanout build/d181 source
build/sk-1.9.0/bin/python -m research.shards.large.fanout build/d181 target
python3 -m research.shards.large.fanout
```

Every worker checks IDs and phase outcomes against the independent
serial ledger. Offline replay checks both ledgers, reconstructs
all placements from the stored source timings and target signals,
and verifies worker order, coverage and timing. The wall clock
excludes the validation references. Scratch adds three calibration
runs and extraction for hybrid. Each cold method includes all
routing and discovery costs on every invocation.

## Result

[All 35 targets](FANOUT_RESULTS.md) matched 218 verdicts. Parsing
removed the graphical lasso file with two serial requests. The
three remaining files consumed a median 4.55 s of summed phase
time on one worker. The group reduced total phase time versus
ungrouped live bytes but increased the median worker spread from
0.81 to 4.50 s. It lost every warm comparison to hybrid, static
bytes and ungrouped live bytes. Its 1.91% against text grouping
missed 2%. Parsing took part of 10.65 ms of preparation.

Exploratory paired comparisons show ungrouped live bytes saved
15.31% against hybrid, with seven wins. Text grouping trailed
ungrouped live bytes by 60.19%. Concentrating the most expensive
files exposes a serious failure mode for unconditional affinity.
The case count alone understates this imbalance.
