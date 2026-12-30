# D79–80 · claim files before collecting them

D78 had a 4.3 s spread with a static file map on cold workers.
Avoid guessing durations of the remaining files. Start one pytest
process per worker and repeatedly collect and run one file at a time.
Each worker has a deterministic first private file. When it finishes,
atomically take the next file from a common list. A worker cannot
claim another file until its last test has completed teardown. The
last file can strand two workers, so schedule likely heavy work early.

Use D55's decreasing maximum normalized share across raw bytes,
compressed bytes and marker counts. Compare no replication (stream)
to first striping just the highest-ranked file on all three processes
by local ordinal (stream_top), then claiming the remaining files in
the same fashion. Also compare using byte order alone without
replication (stream_bytes). These policies need no prior timings.
Charge all feature extraction, collection, scheduling and process
overhead. Check every worker's IDs in claim order against the serial
reference and all selected phases against the same reference.
Replay the ownership log and require exact coverage. Profile repeated
collection and process spread. Explicitly treat session fixture
lifetimes and collection hooks as potential limitations of this
experimental pytest backend.

Freeze two known panels before timing. D79 uses D78 conversions and
windows, seed 2104. D80 uses D76 arithmetic and time, seed 2105.
Use D78 pins, verification, calibration charges, three workers and
seven shuffled blocks. Start from cyclic, bytes, median hybrid,
lpt_one, adaptive, slack, static_single, stream_bytes, stream,
stream_top. Require four wins and at least 5% lower paired median
scratch wall against each other cold control on both panels to
favor stream_top. No designated failures.

## D79 result

All [70 measured comparisons](COMBINED_STREAM.md) preserved the
22,078 outcomes. A single untimed-for-comparison stream_top smoke
run on the same target preceded the randomized blocks. Stream_top
beat hybrid in all blocks at 1.151× and slack at 1.054×, yet lost
all blocks to stream_bytes. The adoption threshold failed.

Exploratory comparison of byte ordering with static byte placement
shows spread falling from 4,086 to 242 ms. Byte dispatch had the
lowest cold median at 5.506 s. It beat warm hybrid 7/7 at 1.183×
and slack 7/7 at 1.077×. Warm one-profile LPT won six blocks against
it with a 5.421 s median but cost 12.636 s including calibration.

Each stream collection calls pytest's session collector with one
path. The last item of each file receives no next item, so even
session fixtures can tear down at file boundaries. Directory hooks,
global collection ordering and plugins may assume a single collection.
The results apply to the tested manifests with plugin autoload off.
Collection is a component of residual time. Its measurement excludes
interpreter startup and initial plugin loading.

## D81 transfer protocol

Before D80 finishes, freeze D79's exploratory byte dispatch winner
on D68's SciPy 1.16.0 → 1.17.0 signal and matrix manifests. This is
a known workload held out of the new dispatch experiments. Use
D68 environments, serial and phase checks, calibration charges and
three workers. Shuffle cyclic, bytes, median hybrid, lpt_one, D71
delta, adaptive width, stream_bytes and stream_bytes_top (same
descending byte order, stripe just the largest file) in seven blocks
with seed 2106. Use only file sizes for dispatch. Require four wins
and 5% lower paired median wall versus each other cold method for
stream_bytes. Report warm comparisons separately. No designated
failures. Preserve the existing D66R exclusion.

## D80 result

On [29,934 arithmetic and time cases](COMBINED_GIANT.md) all
70 runs preserved every outcome. Leaving the giant file on one
worker cost byte dispatch 9.762 s with 4.202 s worker spread.
Stream_top reached 7.558 s and 352 ms spread, beating hybrid
7/7 at 1.140×. It won cold by standalone median, but improved
only 1.007× over static_single on paired wall. Warm adaptive
won six blocks against it. The 5% threshold failed here too.
