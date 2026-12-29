# D13 · new repositories and a calibration-free comparator

Freeze before timing. Use two new projects pinned in holdout.json. Build
libyaml with upstream run-parser on a fixed valid YAML document. Require an
explicit success marker because errors may exit zero. Build portable libpng
with the upstream prebuilt configuration, ARM NEON disabled, system zlib and
pngtest on the project's pngtest.png. Require an explicit pass marker and
a nonempty output PNG. Compare executable, stdout, stderr and any output PNG
bytes between methods. Each block starts with one earlier release calibration.

Repeat D12's four-worker cold design in seven randomized blocks per project
(seed 2036, shared generator). Compare fresh Ninja, Ninja with the prior log,
lexical submission, decreasing current source byte length and decreasing
prior object duration. Use the same prior log for both informed strategies.
Lexical ties. Charge source stat calls, log parsing, ordering, compilation,
link, executable read and test in the wall interval. Audit digests afterward.
Exclude controller startup, checkout and preparation. No object reuse.
The custom runners use the same thread pool implementation.

Primary paired ratios are informed Ninja / prior-duration and fresh Ninja /
source-size. Report both, their within-runner comparison, lexical controls,
all blocks and a one-use calibration charge. No pooling. Require a median
ratio above one and a majority of wins on both projects for each policy
to transfer. No claims about incremental scheduling or general superiority.
