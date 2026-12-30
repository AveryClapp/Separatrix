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
