# D34 · learn placement from prior parallel pandas jobs

Freeze before timing previously unused DataFrame components. Use the
D32R environments and dateutil pin, pandas 2.3.2 then 2.3.3. Take
tests/frame/methods/test_NAME.py in the following order.

```
align assign astype clip compare convert_dtypes count cov_corr describe
diff drop drop_duplicates dropna duplicated fillna interpolate isin join
map nlargest quantile rank reindex rename replace reset_index set_index
shift sort_index sort_values transpose value_counts
```

D32R favored median routing and byte placement won cold. Determine
whether those results transfer without standalone timing calibration.
Run three prior jobs using the byte rule. Record full protocol durations
within their three parallel workers and reassemble timing vectors by
original collection index. Each job must pass the complete D32R oracle
and phase checks. Use a separate serial reference per release, exclusively
for validation. Include D32R seeding and process isolation. No failing
test is designated. Reject unexpected verdicts.

Compare full cyclic, ordinary byte routing, three-job individual hybrid,
one-job median beam using the first vector, three-job median beam and
three-job scenario beam. Keep D32R placement and cost parameters. Seven
randomized blocks, seed 2059. Charge reading target file sizes in byte
placement and source publication in timing-based arms. Report warm wall,
first use with loading and reassembly, and scratch adding the actual
required prior job costs. Only treat prior jobs as sunk where they
would already run. Exclude installation and serial validation references.
Require at least 5% lower median paired warm wall and four wins versus
each alternative to favor scenario beam. Also compare one versus three
prior jobs and byte routing versus learned placement. No target timing
enters any placement decision.

## Reproduction

Use the [D32R environments](SERIES.md) and a new output path. The
source invocation executes an independent validation reference and
three file-size jobs. The target invocation takes an independent
reference and executes 42 timed jobs. Both releases use a separate
working directory for each worker, deterministic per-item legacy NumPy
seeds and the original upstream pytest configuration.

```sh
build/series-2.3.2/bin/python -m research.shards.large.frame build/frame-local
build/series-2.3.3/bin/python -m research.shards.large.frame build/frame-local
python3 -m research.shards.large.frame_report build/frame-local
```

The one-job column uses the first source timing vector only. For
conservative first-use accounting, it pays for loading the entire
source archive and reconstructing all three vectors as the harness
does once. Scratch adds just its first source job. Full hybrid uses
the three-job medians. Point estimates are computed inside the routing
timer. Worker planning includes reading published data. Cyclic and
byte placement never read timing profiles. All arms verify every
selected item and phase against the corresponding ordered reference,
including upstream skips and expected failures. No historical failure
was designated.

```sh
python3 -m research.shards.large.frame_report | diff - research/shards/large/FRAME_RESULTS.md
python3 -m unittest research.shards.test_sharding
```

## Outcome

[Scenario beam](FRAME_RESULTS.md) beat individual hybrid on every
pair, with a median ratio of 1.081×. It lost six pairs to median beam
and five to the first observation alone. File-size placement won from
scratch. On this panel, multiple historical jobs do not justify extra
profiling. The history rule relies on preserved item identities and
all IDs matched across these releases.
