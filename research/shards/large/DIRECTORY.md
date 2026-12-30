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
