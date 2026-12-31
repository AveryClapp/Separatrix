# D187–191 · hedge the early file claims

D186 found that the strongest simple competitor to individual
hybrid was a live queue ordered by file size. Historical costs
can expose expensive small files but can miss a newly expensive
fixture. Test a schedule that hedges across both signals before
the next timing runs.

For each of three historical protocol vectors use summed file
time plus 50 microseconds per case as in D179. The fourth vector
is current file bytes. At position k, the best k files for a
single vector would cover its k largest entries. Subtract the
mass of our proposed k-file prefix from that ideal and divide
by the vector total. Pick the next file minimizing the largest
of those four shortfalls, then their sum, then manifest order.
The first three selections are initial worker assignments.
Remaining files go to workers as they finish. This minimizes
one-step worst missed mass given the fixed prefix. There is
no guarantee for elapsed time, future positions or correlated
fixture work. Exact integer comparisons take quadratic time in
file count for fixed scenario count.

Compare median individual hybrid, live bytes, D179 ungrouped
peak historical share without its unused text scan, and frontier.
Use fresh shuffled blocks, seven per panel, seeds 10187–10191
in order on D186 union, NetworkX, SciPy, pooled pandas and
D181 fanout. Existing manifests, new timing runs with transfer
from older releases. No independent project holdout or designated
regression in these panels. Freeze the rule across projects.
Require at least four wins and paired median warm savings of
5% against hybrid and 2% against each live control per panel.
Retain misses. Report how much the initial assignments changed.

Keep three workers, all cases, pins, independent serial checks,
per-ID seeds and full phase and claim checks. Include profile
reads, routing, process and fixture costs. Add all three source
jobs and profile extraction and writing to scratch for every
history arm. Live bytes pays no calibration. Exclude serial
validation references. Flag civil versus elapsed differences
over one second without dropping runs.
