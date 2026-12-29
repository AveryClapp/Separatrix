# D16 · separate test parallelism from compile order

After D15, reuse json-c's project and the same four transitions. Use the
unmodified and source-size declarations crossed with CTest -j1 and -j4.
All arms still use four Ninja workers. The selected upstream scripts
change into per-test scratch directories. Require all five generated .out
files to match byte for byte across all observations, in addition to D15's
checks. Verify that each output was freshly produced by removing previously
recorded .out files before each dispatch outside timing.

Use seven randomized blocks, seed 2041, a common fresh CMake template,
one independent build directory state per arm and block and all D15 timing
boundaries. Primary comparison is original parallel / size parallel for
the entire sequence. Report this and both within-order parallel speedups,
including block totals and stage medians. Require strict majority and median
above one to advance size ordering on this workload. This post hoc study
uses the same release and checks how conclusions depend on concurrency.
