# D117–118 · recover dependency signals hidden in fixture parameters

D114 saw only one literal match on Series. The failing describe
test receives the changed dependency via a fixture. A conftest
constant holds dateutil timezone strings, a second constant
derives display names, and a decorated fixture uses both.
Freeze an exploratory follow-up before reading D116 timing.

Read the root conftest as Python syntax without importing it.
Propagate the changed dependency name from matching string constants
and imports through simple module assignments and pytest fixture
decorators to a fixed point. Include simple aliases of fixtures.
Scan each test file for any of those fixture identifiers with word
boundaries. This is a deliberately approximate dependency graph.
It can overmatch comments and miss dynamic or nested fixtures.
No test is dropped. Rank files containing a matching fixture
identifier or the original dependency literal first, in descending
byte order. Retain D114's stable local node-ID priority and live
claims. Measure all metadata reads and graph construction inside
the job. Recompute from scratch every time.

D117 Series and D118 datetime repeat D114 and D116 with seeds 4108
and 4109. Compare hybrid, bytes_first, hint, literal and fixture in
seven shuffled blocks each. Retain all timestamp, coverage and
phase checks, including D116's setup errors. Report paired median
first failed call, first error and complete wall with warm and
scratch accounting. Seek at least four wins and 5% call savings
against both literal and bytes_first with at most 5% paired median
wall regression on each panel. Compare against historical hint
separately. Both suites are known now. This does not establish
transfer to another dependency change.

## Reproduction

Use [D114–116](LITERAL.md) environments and the saved datetime
source and target references in build/literal-dates.

```sh
PY=build/d33-env/bin/python
"$PY" -m research.shards.large.literal series build/fixture-series.json --fixtures
"$PY" -m research.shards.large.literal datetime build/literal-dates/fixture.json --fixtures
python3 -m research.shards.large.literal_report series build/fixture-series.json --fixtures
python3 -m research.shards.large.literal_report datetime --fixtures | diff - research/shards/large/FIXTURE_DATETIME.md
```

## Results

On [Series](FIXTURE_SERIES.md), the graph identified six fixture
names. The rule matched three files including both affected files.
It reached a failed call in 745 ms and beat literal and bytes_first
in seven of seven blocks with paired median savings of 13.46% and
7.92%. Warm hint won five of seven comparisons with fixture.

On [datetime](FIXTURE_DATETIME.md), first failed call took 768 ms,
7.66% faster than bytes_first and 0.75% slower than literal by
paired median. Fixture lost all seven blocks to literal and missed
the joint threshold. All 70 jobs across the two panels reproduced
their full references.

### D119 · why did the panels differ?

[Post hoc coverage](FIXTURE_COVERAGE.md) shows Series went from
one to all three affected IDs in the first three files. On datetime
the fixture rule found all 14 affected files versus 11 by literal.
Both rules put 40 of 177 affected IDs in the first three files.
Better coverage does not ensure earlier feedback. This diagnosis
uses known labels after scheduling. The following command also
checks file lengths, fixture names and both match lists against the
installed target wheel. Omit --wheel to replay saved lists offline.

```sh
build/d33-env/bin/python -m research.shards.large.fixture_report --wheel | diff - research/shards/large/FIXTURE_COVERAGE.md
```

## D120 · change the dependency on a disjoint failure panel

Before collecting failure labels, transfer the unchanged D117–118
fixture rule to D96's 61 pandas modules, disjoint from D114–118.
Their passing costs and IDs are known. Use pandas 2.3.2 with
python-dateutil 2.9.0.post0 → 4.0.0 and D116's exact phase
transition rules. The failure counts are unknown. Require all
source IDs and phases to agree with D96, then both target serial
runs to agree. Keep setup errors separate. If no failed calls are
observed, report the discovery outcome and omit detection timing.
Otherwise repeat D117's five methods in seven blocks with seed
4110 and the same joint criterion. No ranking parameters may
change after discovery.

### D120 results

The two serial runs on the new dependency agreed on 18 failed calls
and two setup errors. [All 35 jobs](FIXTURE_INDEX.md) preserved
12,447 verdicts. Fixture ranking put 18 of 20 affected IDs into
the first three files versus eight for literal. Median time to
a failed call was 735 ms, including 7.89 ms of preparation. Paired
median savings were 48.24% versus warm individual hybrid, 20.87%
versus bytes_first and 7.33% versus literal. Full wall fell 14.95%
versus hybrid. This panel passed the joint criterion.

Historical hint won six of seven warm detection comparisons by
a paired median of 0.68%. Its scratch cost includes three serial
source runs even though the hint itself requires only test IDs.
The main evidence for fixture propagation comes from the two
history-free controls. Only one dependency change was tested.

```sh
build/series-2.3.2/bin/python -m research.shards.large.datetime_reference build/fixture-index --index
build/d33-env/bin/python -m research.shards.large.datetime_reference build/fixture-index --index
build/d33-env/bin/python -m research.shards.large.literal index build/fixture-index/live.json --fixtures
python3 -m research.shards.large.literal_report index --fixtures | diff - research/shards/large/FIXTURE_INDEX.md
```
