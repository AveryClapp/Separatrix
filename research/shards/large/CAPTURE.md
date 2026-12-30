# D148–152 · avoid redundant empty capture operations

D135–138 put a 1.04% ceiling on savings from balancing alone
at fixed worker time. D147 measured over five seconds on the
longest mixed worker outside test phases. Check whether empty
output capture contributes enough work to matter. Freeze before
timing.

## Intervention

On pinned pytest 8.3.5 and CPython 3.12.16, global descriptor
capture reads stdout and stderr after setup, call and teardown.
The text implementation seeks to zero, reads, seeks again and
truncates even on silence. Keep descriptor capture active.
In the experimental arm, seek to zero as usual to reset the text
stream and flush writes. If the underlying regular file has size
zero, return the empty string immediately. Otherwise use the
original implementation. Leave binary capture, stdin, fixture
capture objects and all other hooks unchanged. Patch only the
two global instances during the worker session. Restore the
methods at cleanup. Assume no unsynchronized background writers
across phase boundaries. This private API experiment is limited
to the pinned runner.

For m capture snapshots with empty fraction p, average extra
cost g per guard and avoided work s per empty snapshot, the
expected worker saving is m(ps − g). The sign can change across
filesystems and output mixtures. Measure the actual fraction and
wall directly. Do not count worker time as serial wall.

## Design

Use the D141 serial directory cutoff on every target, avoiding
a simultaneous change to the D145 overlap policy. Seven fresh
shuffled blocks on index, mixed pandas, NetworkX, pooled pandas
and SciPy with seeds 10148–10152. Keep the source scout unchanged
and charge catalog, profile write, restore, load and planning.
Cross standard versus guarded capture with individual hybrid
and single-model dispatch (fixture priority on index). Use the
D129 release environments and D147 mixed settings. Retain all
serial, protocol, claim, property, coverage, phase, order and
event checks. Compare nonempty captured section identities on
each target. No captured payloads are archived. Test text and
native writes, invalid UTF-8, empty reads and fixture isolation
separately. Stop a panel on drift and preserve the failure.
Make only one attempt per panel, given D144.

Report median target and pair times, separate prior calibration,
worker plans, phase and residual costs, and time to first failed
call, first setup error and either for the historical regression.
Require four wins and 2% paired median target savings on both
mixed and pooled live jobs, at most 2% regression on every other
live panel and at most 5% regression to first failed call. Report
hybrid effects separately. Pooled overlaps mixed. These are
repetitions on known release pairs.

## Reproduction

Use [D141 environments and job boundaries](DIRECTORY.md).
Run the isolated differential probe on each target interpreter.
It compares actual text, native writes, invalid bytes, teardown,
silent tests and capture fixtures including repeated reads. The
real panels compare section identities and retain normal capture
and verdict checks. The offline cache check verifies the cutoff
and identical admitted paths across arms within a block. These
runs have no independent full restore control.

```sh
for spec in 'index d33-env' 'mixed series-2.3.3' 'graph nx-3.5' 'pooled series-2.3.3' 'numerical family-1.17.0'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.capture_probe || exit 1
  "build/$2/bin/python" -m research.shards.large.transfer_cache "$1" "build/guard-$1.json" --capture-study &&
    python3 -m research.shards.large.capture_report "$1" "build/guard-$1.json"
done
```

## D148 incompatible configuration

Pandas' installed pyproject.toml specifies --capture=no in addopts.
The first index worker rejected the missing descriptor capture at
session start. There was no complete block. The standalone probe
ran in a temporary project and therefore did not detect this
configuration. Leave upstream settings intact. This rules out
descriptor capture as the source of D147's pandas overhead.

## D149 and D150

D149 mixed stopped on the same missing global descriptor capture
at session start. No target block completed. On [NetworkX](CAPTURE_GRAPH.md)
all 28 jobs matched 2,244 verdicts. The guard observed a median
13,590 empty snapshots in live jobs, with zero median fallbacks.
Live target time regressed 2.25% in paired medians. Hybrid saved
2.31%. The guard failed the live requirement even with this high
empty fraction. Stock live dispatch saved 31.23% against stock
hybrid. The sign change across schedulers limits the inference
from this small sample.

## D151 and D152

D151 pooled stopped at the same session-start check as D148 and
D149. On [SciPy](CAPTURE_NUMERICAL.md) all 28 jobs matched 1,531
verdicts. The guard saw a median 9,210 empty snapshots in live
jobs and zero median fallbacks. It regressed 0.86% versus stock
live, inside the 2% tolerance. Hybrid saved 3.24%. Stock live
beat stock hybrid by 19.87%.

Do not adopt the guard. The two larger panels cannot measure it
under upstream settings, and neither compatible live panel
showed a median speedup. The standalone probe is where nonempty
capture and fallback behavior were exercised.
