# D74 · reserve time for dependency matches

[D60](FOCUS.md) prioritized files mentioning dateutil literally.
The first failure came from another file with dateutil in generated
IDs. Before timing, freeze a replay using prior IDs. The [D33](DATEUTIL.md)
three failures are known. Six prior IDs contain dateutil across
test_interpolate.py and test_describe.py, including two known failures.
This experiment can measure response to a dependency signal but cannot
establish unseen regression prediction.

Start at D42's robust whole-file map. In each of three prior protocol
scenarios estimate worker completion as all assigned protocol time
plus 50 µs per assigned item for collection. Estimate the time to
finish dependency matches by that same collection charge plus just
the assigned matching protocol times. Ignore workers with no matches
for this second metric. Minimize the worst match time across workers
and scenarios, breaking ties by worst full completion. Require predicted
worst full completion within 5% of the original robust map. Use four
best-improvement passes over the D70 move/swap neighborhood, keeping
three nonempty workers. Use only prior IDs and protocol timings and
the literal dependency name. Preserve the original map if no ID matches.

Compare D42's methods in order then prefix and prefix_first. Use
the D42 environment, archive charges, stable dependency-first ID
order for methods ending in _first, exact phase and failure checks
and three workers. Run all tests through completion. Use seven shuffled
blocks with seed 2099. Measure first failure from launch through
the first failed call report. Require four wins and 5% lower paired
median warm detection against every control and at most 5% higher
paired median full wall than robust_first to favor prefix_first.
Include the cost of search. Keep cold comparisons with bytes_first.

## Result

[All 70 jobs](PREFIX_RESULTS.md) completed all 2,848 items and
reproduced exactly the three known failures. Prefix with priority
had the lowest warm medians for detection (874 ms) and completion
(1,443 ms). It beat individual hybrid 7/7 at 1.470× on detection
and hybrid with the same ID priority 7/7 at 1.208×.

The modeled worst match time fell from 53.92 to 37.01 ms before
common startup. Actual first detection beat robust_first 6/7 at
1.009× and bytes_first 5/7 at 1.010×. The paired full completion
ratio to robust_first was 0.999×. The full-wall guard passed but
the detection threshold failed. Bytes with priority needed no
history and detected failure in 884 ms from scratch versus 10,715 ms
for prefix with priority. The direct dependency naming signal and
known failures limit generalization.

## Reproduction

Use the [D33 target environment](DATEUTIL.md) with a fresh result
path. The final command uses only the committed archives.

```sh
build/d33-env/bin/python -m research.shards.large.prefix build/prefix-local.json
python3 -m research.shards.large.prefix_report build/prefix-local.json
python3 -m research.shards.large.prefix_report | diff - research/shards/large/PREFIX_RESULTS.md
```
