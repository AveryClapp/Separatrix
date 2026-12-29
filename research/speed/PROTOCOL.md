# D4 · A falsifiable 1,000× CI target

Question 1. Can reuse alone provide 1,000× shorter time to an equivalent
complete verdict on **every** measured transition? Question 2. What does
partitioning buy over whole-job reuse? This follows the D3 pilot. We know
the four defects and all D3 results. This is a new endpoint on the same sample.
Freeze before D4 timing. Preserve negative results.

## Fixed panel

One serial job has seven independent components. Four run the complete D3
component suites under the exact original contracts. Three are small synthetic
build or runtime controls in C, Rust and JavaScript, each with a deterministic
functional check, an incorrect version and a repair. Their purpose is to
exercise different toolchains. They are not historical regressions.
Use this fixed sequence in every block.

1. Cold, all parents
2. Repeat identical parents
3. Introduce the Click regression alone
4. Repeat the failing job
5. Repair Click alone
6. Introduce all seven errors
7. Repair all seven
8. Repeat the repaired job

Compare full execution, one last successful whole-job key and one last
successful key per component. Never store failures as successes. Retain the
last success across failures. Cache hits must reproduce the complete ordered
verdict vector. For pytest compare all collected IDs and failing IDs, checking
the original failure set. Abort on drift, unexpected exit or invalid test.
Each method starts empty per block. Run five blocks with method order shuffled
within each transition by a single seed-2027 generator. No concurrent jobs.

Measure from dispatch in a resident controller until all results are available.
Charge input discovery, hashing, lookup, launches, compilation, test execution,
output verification and cache updates to their users. Exclude provisioning,
controller startup and the independent audit comparing methods. Count a
complete sequence including cold costs. No network, remote cache, queueing,
artifact delivery or production gating. Use local memory and immutable inputs
in one fixed environment. Report every raw time, hit pattern and verdict.

Primary statistic per transition is median of paired full / partitioned wall
ratios. The strict goal requires at least 1000 in every transition with no
disagreement. Also report paired whole / partitioned, full / whole, and ratios
of summed times per block. Resample whole blocks for a descriptive spread,
never count the eight correlated transitions as independent projects.
This finite panel can refute a universal claim. It cannot establish one.
