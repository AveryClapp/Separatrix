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

## Result

[All 77 jobs](FOCUS_RESULTS.md) ran all 2,848 items and reproduced
exactly three failures. Focus with priority reached the first failure
in 927 ms versus 1,312 ms for individual hybrid, winning seven blocks
at 1.425×. With priority on both sides the ratio fell to 1.176×.
The new method lost five blocks to byte placement with priority
(901 ms median) and increased paired median completion time by 16.5%.
Both adoption criteria failed.

Worker zero collected just 225 items with focus. Without priority it
reported the first failure in test_fillna.py every time. With priority
the first failure always came from test_describe.py on worker two,
where dateutil appeared in generated IDs despite being absent from
the file text. The literal match therefore targeted a different worker
from the one determining feedback latency. Worker one collected 2,012
items. Retain the simpler bytes_first baseline for cold feedback.

## Reproduction

Use [D33's environment](DATEUTIL.md) and a fresh result path.
The final command runs offline against the committed archive.

```sh
build/d33-env/bin/python -m research.shards.large.focus build/focus-local.json
python3 -m research.shards.large.focus_report build/focus-local.json
python3 -m research.shards.large.focus_report | diff - research/shards/large/FOCUS_RESULTS.md
```
