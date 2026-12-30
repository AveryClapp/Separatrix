# D141–144 · amortize repeated path traversal

D139 spent longer restoring local bytecode than finding the first
failed call after dispatch. D135–138 left at most 1.04% for better
balance alone. Test reducing the cost of the identical validated
set of compiled files. Freeze before timing.

## Method

Group admitted paths by source directory and open each directory
once per group. Use relative descriptor operations for header reads,
source comparison and linking. Create a destination directory only
on the first eligible file. Use one source descriptor for identical
source paths. Skip reading both bodies only when both sources are
the same underlying regular file. Otherwise compare the bytes.
Retain timestamp, size, magic, flags and symlink checks. Keep the
D129 trust boundary of immutable local installations and private
experiment caches. No remote artifacts. Reorder the result back
to the original selected order. Require exact admission equality
with the path-based control. Directory operations should scale
with directories rather than files. File validation and linking
still scale with files.

## Design

Use the [D129 protocol](TRANSFER_CACHE.md), unmodified source
scouts and writer switching, seven shuffled paired blocks on each
of the dateutil index, NetworkX, SciPy and mixed pandas panels
in that order with seeds 9111–9114. Keep D120 fixture priority on
the regression and D135 single-model dispatch on passing panels.
All jobs use three workers. Repeat serial validation on both
releases and retain all verdict, order, property and event checks.

Compare standard full restore, directory full, D133 serial cutoff,
directory cutoff, largest-first half budget and no restore. Add
individual hybrid with directory full for matched scheduling.
Use the four full and cutoff live arms and matched hybrid on mixed.
Measure target time including restore and read, prior job and
calibration separately, planning, test phases and worker time.
On index measure first failed call, first setup error and first
of either. No early termination.

Require directory full to save 20% on restore and 2% on target
time against standard full in paired medians with at least four
wins each on every panel. Require the same against standard cutoff
separately for directory cutoff. On index additionally require 5%
faster first failed call in four or more wins for each comparison
using paired median savings. Report misses and retain all controls.

## Reproduction

Use the [D129 environments and timing boundaries](TRANSFER_CACHE.md)
on a POSIX host supporting directory-relative hard links and
no-follow opens. Use a fresh output path per measurement. For
offline replay omit the JSON argument. Directory uses all eligible
files, compact uses the frozen D133 cutoff of 14,174 bytes. Bound
is the original implementation of that cutoff.

```sh
for spec in 'index d33-env' 'graph nx-3.5' 'numerical family-1.17.0' 'mixed series-2.3.3'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.transfer_cache "$1" "build/dir-$1.json" --directory || exit 1
  python3 -m research.shards.large.directory_report "$1" "build/dir-$1.json"
done
```

The offline audit derives the eligible set from standard full
restore and verifies exact path lists in every arm. Revalidating
the actual files requires rerunning the experiment. Hard links,
shared paths and host filesystem state limit transfer to other
runners. Unavailable or changed sources cannot be reused.

## D141 · dateutil replay

[All 49 targets](DIRECTORY_INDEX.md) preserved 18 failed calls,
two setup errors and all other verdicts. Directory full reduced
restore time by 11.61% and target wall by 3.39% in paired medians.
Directory cutoff saved 9.73% on restore and 0.87% on wall against
standard cutoff. Both missed the 20% restore requirement.

Cutoff with directory restore reached the first failed call in
595 ms at the median versus 702 ms with directory full. Holding
directory full fixed, fixture priority saved 50.71% to first
failed call and 16.22% to completion against individual hybrid.
All 305 admitted cutoff files in the first block were already
present on all three source workers at session start. Startup
presence alone cannot order these transfers.

## D142 · NetworkX

[All 49 targets](DIRECTORY_GRAPH.md) matched 2,244 verdicts.
Full directory restore saved 14.85% on restore and 6.68% on
target time versus standard full. With the D133 cutoff the
savings were 6.24% and 2.88%. Both missed the restore goal.
Comparing identical full directory reuse, single-model live
dispatch saved 27.26% against hybrid, or 14.47% including the
prior job. Cutoff and directory restore together saved 20.20%
against empty caches on single-model dispatch.

## D143 · SciPy

[The numerical transfer](DIRECTORY_NUMERICAL.md) illustrates why
restore timing alone is insufficient. Directory full reduced
restore cost in six of seven blocks by a paired median of 9.54%.
Target completion regressed 1.16%. With the cutoff, 6.06% lower
restore cost accompanied a 2.06% regression. Both variants missed.
All 49 targets matched 1,531 verdicts. Single-model dispatch beat
hybrid in seven blocks by 13.28% with matched directory full.

## D144 · stopped before the first target job

The target serial reference matched. The first source scout on
pandas 2.3.2 then failed a call in
`tests/base/test_unique.py::test_unique_bad_unicode[series]`.
The NumPy array returned by unique had shape (2,) where the
test expected (1,). The test constructs a Series with two copies
of a lone surrogate. The upstream test carries a single_cpu mark.
It is a fixed example outside the D125 Hypothesis policy. The
source worker was running its normal sequence of claimed files.

The fail-closed worker check stopped measurement before any
target restore. No complete block or schedule comparison exists
for this attempt. The failure cannot be attributed to either
target restore path. Its cause and frequency are unresolved.

## D147 · replication fixed after the D144 stop

Run exactly one fresh invocation of the mixed protocol with
the original seed, environments and checks. No case exclusions,
automatic retries or changed expectations. Keep both attempts
visible even if the failure does not recur. Any complete blocks
from this replication are conditional on passing the source and
target checks. They cannot establish general verdict reliability.
If any verdict drifts again, stop and retain the new diagnostic.

## D147 result

[The single replication](DIRECTORY_MIXED.md) completed. Seven
scouts matched 51,741 source verdicts and all 35 targets matched
51,911 verdicts. The D144 failure did not recur. Its cause remains
unresolved, so these timings describe the completed invocation
only. The source failure remains a blocker for assuming reliable
unattended execution of this panel.

Directory full saved 7.56% on restore and 0.36% on target wall.
Directory cutoff saved 15.84% on restore but regressed 0.64%
on wall. Neither passed. With identical directory full reuse,
single-model dispatch saved 21.28% against hybrid on target
wall and 11.66% including the source job.
