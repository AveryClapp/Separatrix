# D5 · exploratory follow-up after D4

D4 repeatedly walked the filesystem even on identical successful trees.
Test an alternative input contract. A resident process receives immutable
snapshots. On the first dispatch of a component revision in a block, read
and frame all file names, modes and contents into an in-memory byte string.
Retain it beside the immutable checkout used for execution. Charge capture
to the receiving method. On **every** dispatch, hash every byte of every
snapshot, including repeats. Do not reuse keys by revision label. A label
only locates the frozen input. No filesystem changes are permitted during
the block. Check the snapshots again after the block outside the timer.
This cannot detect transient modifications. Reject drift and unsafe inputs.

Repeat the D4 sequence, baseline and component strategy in five fresh blocks
with seed 2028, shuffling the two policies at each step. Keep all validation
and charging rules. Compare the new strategy against contemporaneous full
runs. Report every transition and the full sequence. The 1,000× gate applies
to every transition. A repeat-only result describes a resident service with
preloaded input, excluding client transfer, and cannot satisfy the gate alone.
No confirmatory comparison across D4 and D5 sessions.
