# D12 · compare with a history-informed baseline

After D11, test transfer from older releases rather than the target's own
timings. Use a single plain Ninja -O2 build of each preceding release in
prior.json to calibrate each block. Give the same actual .ninja_log to a
clean Ninja build directory and the longest-first controller. Reuse neither
objects nor binaries. Compare those two to fresh Ninja. Use the D8 projects,
identical target flags, outputs and D11 boundary, four workers, seven blocks,
seed 2035 and randomized order within each block. This tests new calibration
on known target releases. No claim of independent replication.

Measure the prerequisite build separately. Include reading the log and
constructing the controller's schedule in target time. For new objects use
the median calibration duration. Report paired median wall ratios, extrema,
win counts and the effect of charging one calibration to both informed
strategies. Check output against archived D8 bytes. Primary comparison
is informed Ninja / longest-first. Keep all outcomes.

Before timing, zlib 1.3's legacy macOS fdopen fallback conflicted with the
current SDK. Define fdopen to itself only for the older Darwin calibration
build to preserve the SDK declaration. Target commands remain unchanged.
