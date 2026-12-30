# D133–134 · when is importing a compiled file worth the restore?

D129 used 733 files on the full live arm. Validation and linking
took 454 ms at the median. The largest-first arm admitted just
79 files and spent 43 ms. Worker presence did not distinguish the
two half-budget selectors on that panel.

## Estimator frozen on D129

Fit a local model on each D129 block, using only the increment
from largest-first to full on live dispatch. Divide incremental
restore ns by additional files to obtain c. Divide the reduction
in job wall excluding restore by additional bytes to obtain b.
The proxy for incremental benefit of a file of size s is bs − c.
If either estimate is nonpositive, reject the fit. Take the maximum
of c/b over all seven blocks and admit only files strictly above
it. The sign is then positive for every training block and every
convex mixture of those fitted coefficients. This is a bound on
a linear surrogate. It ignores interactions, cache misses and
which worker reaches the file first. It does not bound actual wall.

Test unchanged on the D130 NetworkX and D131 numerical panels,
with no access to either panel's results when choosing the rule.
No cap applies to this follow-up. Report admitted bytes. Reuse
the D129–132 experiment and checks, adding a three-thread validation
and linking variant that splits the candidate list round-robin.
All restore threads must finish before the three test workers
launch. Use both serial and threaded versions of full and threshold,
plus serial largest-first, live without reuse and hybrid full.
Use seven fresh paired blocks, seeds 7112 and 7113.

Require at least four wins and 5% paired median target savings
for the threshold versus serial full on both panels and at most
2% regression versus largest-first. Separately require four wins
and 5% savings for threaded full versus serial full. Compare
threaded threshold against threaded full without selecting a new
cutoff from these results. Report all arms even if the rule fails.

## Fitted value and reproduction

The seven D129 crossover sizes in block order were 10,428.54,
14,167.05, 12,393.72, 12,080.72, 14,173.87, 10,777.67 and
13,483.87 bytes. Use exact rational arithmetic and include files
from 14,174 bytes. The timed path uses the frozen integer. Offline
verification recomputes it from the archived D129 records.

Use the [D129–132 environments and job boundaries](TRANSFER_CACHE.md).
The suffixes bound and bounded denote serial and threaded threshold
admission respectively. Threaded denotes full concurrent admission.
All three use robust dispatch. Record the same logical volume and
include thread creation and teardown in restore.

```sh
for spec in 'graph nx-3.5' 'numerical family-1.17.0'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.transfer_cache "$1" "build/cost-$1.json" --cost || exit 1
  python3 -m research.shards.large.transfer_report "$1" "build/cost-$1.json" --cost
done
```

## D133 result

[NetworkX](IMPORT_COST_GRAPH.md) met the serial threshold criterion.
It restored 492 of 1,214 eligible files (23.82 of 27.05 MiB),
reducing median restore time from 730 to 283 ms. Paired target
savings were 10.70% against full in seven wins and 4.01% against
largest-first in six wins. Largest-first used only 14.27 MiB.
Including the source job reduced the savings against full to 4.95%.

Threaded full won six times but saved just 3.95%, missing its
criterion. Applying the cutoff with three threads saved 7.15%
against threaded full and 3.06% against the serial threshold.
Under identical serial full reuse, robust placement beat hybrid
in seven blocks by a median 26.23%. All 49 target runs preserved
2,244 verdicts.

## D134 result and decision

[The SciPy panel](IMPORT_COST_NUMERICAL.md) also met the serial
threshold criterion. It restored 212 of 505 eligible files
(9.68 of 11.08 MiB) in 122 ms versus 327 ms for full. It saved
6.02% versus full and 5.12% versus largest-first, with six wins
each. Source plus target savings versus full fell to 2.79%.
With both schedulers restoring the full cache, robust placement
saved 18.30% against hybrid in seven wins. All 49 target jobs
matched 1,531 verdicts.

Threaded full saved only 1.01%. Threading the threshold reduced
restore time to 95 ms but lost 3.06% on target wall versus serial
threshold. Neither panel cleared the threaded full criterion.

Carry the frozen serial cutoff forward as an experimental control.
It passed both transfer tests on this machine. Both panels used
the same interpreter, storage and many of the same modules as the
training job. The fitted costs can change on remote caches or
other filesystems. These results do not establish a general cutoff.
