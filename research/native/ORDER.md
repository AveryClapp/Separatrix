# D11 · cold compilation order

Exploratory follow-up motivated by the D8 profiles. LZ4 had one near-critical
object. Lua and zlib had a gap between the slowest object, mean worker load
and elapsed build time. Test a scheduling change on unseen timing blocks of
the same sources. This is not a project holdout.

Freeze before timing. Use the pinned D8 snapshots and identical -O2 commands.
Train object weights once from the median of the five archived D8 cold
plain Ninja action durations. Compare four workers under fresh Ninja,
a resident controller submitting the same commands lexically, and that
controller submitting them longest predicted duration first (lexical ties).
Keep link order fixed to preserve identical artifact bytes. No compiler
cache, retained object, phased barrier between compilation groups, or
test skipping. Empty output tree per trial. Use seven blocks per project,
shuffle method order within blocks with seed 2034. Include scheduling,
thread pool, dependency file generation, compilation, link, binary read
and example execution. Exclude controller startup, checkout, initial graph
generation and offline training. Report the training source, which requires
prior builds. The custom runner targets cold builds only and has no
incremental dependency database. Compare schedule effects primarily within
that runner. Include complete wall time against Ninja as an external control.

Record each object duration and start, link, build and test times. Check
executables and stdout against D8. Report paired median wall ratios and
ranges. Retain all three projects. No universal scheduling claim.
