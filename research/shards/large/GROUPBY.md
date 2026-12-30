# D30 · bounded routing on pandas groupby

Freeze before timing a new repository. Transfer from pandas 2.3.2 to
2.3.3 on CPython 3.12.16 with NumPy 2.3.1. Use these twelve upstream
files under tests/groupby in order, each named test_NAME.py.

```
apply categorical counting cumulative filters groupby_dropna
grouping indexing missing numeric_only reductions groupby_subclass
```

Use three serial source observations and a separate target verification
run. No target durations or IDs may enter file placement. Use the D25R
per-item legacy NumPy seed, single-thread limits and D28 outcome checks.
No historical failure is designated. Abort on unexpected failures.

Compare full cyclic, full individual median hybrid, whole-file LPT by
median source file time, and bounded minimax routing with scenario energy
inside each file. All use three fresh worker processes. Use the same
50 microsecond per-item dispatch and collection assumptions as D28 for
routing. Whole-file LPT counts both charges and opens each file once.
Full hybrid uses phase sums. No alias extensions specific to pandas.

For twelve files, enumerating seven nonempty worker subsets per file
would require over 13 billion maps. Instead, process files in descending
worst total phase time with dispatch, ties in manifest order. Expand all
seven subsets, quotient by permutation of worker load vectors and retain
32 states per depth. Rank by worst load across workers and observations,
then sum of squared loads, then mask sequence. Require all workers active
at completion. This is a heuristic without an optimality claim.

Use seven blocks, seed 2055. Report paired warm wall ratios, ranges,
wins, planning, process residual, cold wall adding source profiles and
serial verification separately. Charge publication and verification to
each job. Cyclic has no calibration. Require four wins and at least 5%
lower paired median warm wall versus all three controls to favor the
bounded planner. This composite comparison cannot isolate the contribution
of scenario scheduling within files.

## Reproduction

Use fresh output paths and a disposable host without credentials.
These commands install pinned wheels and execute upstream code.
The first invocation saves the prior observations. The second reads
them and collects the new release independently in each worker.
Target IDs and phase outcomes from a separate serial process are used
only for verification. If any worker observes a different ordered
collection or a different phase outcome, the run aborts.

```sh
uv venv --python 3.12.16 build/pd-old
uv venv --python 3.12.16 build/pd-new
req=research/shards/large/pandas-requirements.txt
sed 's/pandas==2.3.2/pandas==2.3.3/' "$req" > build/pd-new.txt
uv pip install --python build/pd-old/bin/python -r "$req"
uv pip install --python build/pd-new/bin/python -r build/pd-new.txt
build/pd-old/bin/python -m research.shards.large.groupby build/d30-local
build/pd-new/bin/python -m research.shards.large.groupby build/d30-local
python3 -m research.shards.large.groupby_report build/d30-local
```

The offline audit recomputes the file maps and all worker assignments
from source observations, checks coverage, timing costs and randomized
block order, and reconstructs the table. A separate test compares the
untruncated search on small instances with exhaustive enumeration.

```sh
python3 -m research.shards.large.groupby_report | diff - research/shards/large/PANDAS.md
python3 -m unittest research.shards.test_sharding
```

## Outcome

[Beam routing](PANDAS.md) lost all seven pairs against every control.
It reduced collection entries relative to full hybrid but the slowest
worker had about 2.91 s of residual time. Post-run inspection found
a substantial mismatch in the source model. On the first profile,
438 skipped or expected-failure cases in test_categorical.py consumed
1.37 s inside the pytest item protocol beyond reported phase durations.
The file was assigned intact to one worker. A uniform 50 microseconds
per item misses this concentration of overhead. This observation
motivates a follow-up and does not prove the cause of the loss.
