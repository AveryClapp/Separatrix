# D159–161 · does a coordinator actually learn about failures early?

Earlier feedback times recorded the pytest hook inside each
worker. The harness read that record after the worker returned.
Measure the gap to receiving a usable node ID and phase in the
coordinator while the tests are still running.

## Protocol frozen before timing

Use the D117–120 dateutil Series, datetime and index panels in
that order. Revalidate the installed target, prior phase ledger
and serial target. Use three workers and upstream default cache
settings as in D117. Run seven fresh blocks per panel, shuffled
with seeds 10159–10161. Cross individual hybrid and fixture
priority with polling-free local notification enabled or disabled.
Keep full execution, complete coverage and all event checks.

For each worker use a private Unix datagram socket pair. Send
only the first failed setup and first failed call on that worker
as they occur. Include node ID, phase and the original monotonic
worker timestamp. Record receipt after decoding in the coordinator
and print a line promptly. Reconcile the stream with the full
worker ledger before accepting the job. A notice is provisional
until all phases and identities have been verified. No early
termination. This measures delivery inside one machine. Provider
logging, network and UI delay are outside the clock.

Report warm time to received failed call and either event,
emission-to-receipt delay, remaining execution after receipt,
wall overhead, preparation, worker planning and processing,
and prior hybrid calibration separately. Count profile read
on every use. Require at least four wins and 10% median reduction
in received time to first failed call versus notifying hybrid,
plus at most 2% paired median wall regression against fixture
without notification on each panel. Require every expected
notice before job completion. Retain misses.

## Reproduction

Use the D120 target wheels. Each enabled worker gets an inherited
socket descriptor. Only the first report of each relevant phase
is sent. The coordinator records the local monotonic time after
decoding the datagram, then prints a provisional JSON line. The
printed per-worker event time starts at dispatch. The report
additionally charges loading. Raw output and tracebacks are not
sent. The final job status still depends on the complete ledger.
Run with an unused output path, or omit it for offline replay.

```sh
for project in series datetime index; do
  build/d33-env/bin/python -m research.shards.large.notice_study "$project" "build/notice-$project.json" || exit 1
done
```

## Results

All 84 jobs matched their reference ledgers. The coordinator
received and reconciled all 167 expected notices, including
setup failures. Maximum observed delivery lag was 0.143 ms.
With fixture priority the coordinator learned about the first
failed call while a median 716–1,960 ms of work remained per
panel. Full execution continued after every notice.

| Panel | Hybrid receipt | Fixture receipt | Receipt savings | Wall savings | Fixture overhead |
|:--|--:|--:|--:|--:|--:|
| [Series](NOTICE_SERIES.md) | 1,242 ms | 753 ms | 39.07% | 9.32% | 0.70% |
| [Datetime](NOTICE_DATETIME.md) | 1,280 ms | 759 ms | 40.77% | 9.12% | 0.14% |
| [Index](NOTICE_INDEX.md) | 1,420 ms | 733 ms | 48.31% | 14.42% | 0.55% |

Receipt columns give warm medians. Savings use the median of
within-block percentage changes with both arms notifying. Fixture
overhead compares against the same scheduler without notices.
All three panels met the criterion. The scheduling comparison
includes both dependency-specific ordering and live file dispatch.
It cannot isolate the contribution of either. These panels share
a dependency transition and some files. Repeated local runs do
not establish generalization to other dependencies or providers.
