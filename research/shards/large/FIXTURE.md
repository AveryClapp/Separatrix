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
