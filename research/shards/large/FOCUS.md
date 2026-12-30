# D60 · collection before the first failure

Freeze a known-failure diagnostic on [D33's dependency change](DATEUTIL.md).
D54 spent over 850 ms reaching the first failed pytest call even
with dependency priority. Test whether reducing the collection load
on a worker assigned dependency-related files helps. Source inspection
already showed that only test_fillna.py mentions dateutil literally.
This is a known failing file. No result here estimates performance
on unseen regressions.

Use D42's controls in order and add expanded_first, focus and
focus_first. Expanded uses [D59's static syntax weights](EXPANSION.md).
Focus reads source bytes once and assigns files containing the literal
dependency name dateutil to worker zero. If none match, fewer than
two other files remain, or matches exceed one third of total bytes,
fall back to D42 byte placement. Otherwise place remaining files
by descending bytes on the lightest eligible worker. Limit worker
zero to one sixth of total bytes when adding nonmatches. Preserve
manifest and worker index ties. Methods ending in _first use the
same stable dateutil ID priority as D42. No failure outcomes or prior
timings enter the new methods. The full validation archive remains
a shared experimental control.

Use D42 environments, calibration accounting, workers, phase checks,
execution-order and exact failure checks. Charge routing, parsing and
all execution. Shuffle seven blocks with seed 2085. Measure first
failure from launch to the first failed call report and run all jobs
to completion. Favor focus_first only if it wins at least four blocks
and lowers paired median detection by at least 5% against every
control while increasing paired median full wall by at most 5%
against bytes_first.
