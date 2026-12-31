# D182 · isolate cold grouping on the D179 manifest

Cold grouping beat static bytes in seven of seven D179 blocks.
Test whether grouping adds value to live claims on the same
files. Use fresh measurements after the D181 run. This is a
replication and ablation on a selected workload.

Keep the D179 1.9.0 serial reference, seeds for individual tests,
three workers, phase verification and file claim checks. Shuffle
static bytes, ungrouped live bytes and D179 cold grouping in
seven blocks with seed 10182. All use zero profiles. Ungrouped
live bytes uses only size metadata. Charge the signal read and
all other routing and process costs. Retain all outcomes.
Require four wins and 5% paired median completion savings against
static bytes and four wins and 2% against ungrouped live bytes
to recommend grouping. No designated failures.
