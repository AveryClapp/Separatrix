# D8 · end-to-end native builds against incremental baselines

Predeclare before timing. Use local macOS arm64 with Apple Clang, four Ninja
workers and the same inputs per method. Compile complete library sources and
one executable for each project in the pinned manifest. Run zlib example,
LZ4 simple_buffer and a deterministic Lua interpreter calculation. These are
real program builds with controlled edits, not project-wide test suites.

Compare Ninja, Ninja with ccache, and an experimental resident Separatrix
artifact cache wrapping Ninja with ccache. Methods have independent build
directories and empty private caches per block. Five blocks per project.
Shuffle within step with a single seed of 2031. Fixed sequence per block:

1. Cold -O2 build
2. No change
3. Add an observable banner in the executable entry point
4. Revert the banner
5. Switch the full build to -Os
6. Return to -O2
7. A previously unseen second banner
8. Repeat the second banner

Every method must deliver identical executable bytes and run the executable
on every step. Require matching successful exits and stdout with expected
banner behavior. The overlay can restore only the final artifact. Its private
Ninja directory remains intact. Use fixed tools and environment and immutable
regular inputs for each step. No sharing across processes or blocks. Charge
input lookup, hashing, build launches, linking, copying to the delivery path,
execution and cache admission. Exclude tool installation, source checkout,
controlled edits, graph generation and independent audit. Profile cold, repeat,
new edits and reversions separately. Capture Ninja action durations from
its log after timing. Overlapping actions are not additive wall time.

Primary statistic is median paired ratio of total sequence wall times per
block versus Ninja with ccache. Also report all blocks, times per stage, and
remove the two reversions as a sensitivity check. Require wins over both
baselines in every project with no verdict mismatch for a local win. No
general superiority claim from this panel. Preserve slower results.

## Instrumentation amendment after first measurement

The initial run retained all 360 wall timings and passed byte comparison,
but indexing .ninja_log by historical length lost the Lua second-banner
compile and link in all ten baseline observations after log compaction.
Preserve initial.json as a timing replication with those action fields
unavailable. Repeat the entire original schedule for the primary profile
using a counted Ninja progress prefix and the final N log entries.
Record process CPU time and child resource counters outside the wall clock.
Keep original criteria and report both sequence estimates.
