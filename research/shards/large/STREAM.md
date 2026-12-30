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
