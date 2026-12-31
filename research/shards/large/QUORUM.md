# D168–171 · use spare startup time for shared imports

D145 background restore lasted 242.97 ms at the median and the
first failed call arrived at 488.04 ms. The D133 cutoff charged
all validation time to the critical path. With overlap, some
additional transfers could finish before the workers need them.
Others could consume resources without saving any compilation.

## Rule fixed before fresh runs

Keep the timestamp-ordered D145 core above 14,173 bytes. After
that core, consider smaller modules in the same timestamp order.
Let m count source workers observing the module at session end.
Model the compilation work saved by size s times the number of
workers that need it. Allow one source observation to disappear
at transfer. The least modeled work saved is s max(0, m − 1).
Admit an extra module only if this exceeds D133's cutoff. This
uses that threshold as a heuristic price in byte units. The
original fit estimates serial wall time, not CPU time per worker.
The decision is robust to one missing observation in the proxy
only. The directory restorer groups files by first directory
occurrence, so finish the core in a separate pass before starting
the tail. Keep atomic publication and all eligibility checks.

Compare early (core only), half (all extras above half the
cutoff), quorum (the rule above) and all (every extra). Use
serial full as a reference for the eligible set. Run individual
hybrid with quorum on every panel. On the dateutil regression use
D120 fixture priority with all five cache policies, delivering
D159 coordinator notifications on every arm including hybrid.
On passing panels use D162 elastic with all five policies and
add D135 single with quorum. Keep the source protocol, trusted
local cache, property and ledger checks of D145. Use three
workers and seven shuffled blocks each on dateutil index,
NetworkX, SciPy and pooled pandas, seeds 10168–10171. Keep
negative comparisons. No target observations determine admission.

Require four wins and 2% paired median target savings over each
background cache control, plus 5% versus matched hybrid. For
index additionally require four wins and 5% faster coordinator
receipt of a failed call against each. Record setup errors and
full completion, without stopping on the first failure. Include
profile read and launch in feedback and the entire join in wall.
Report calibration, source telemetry, planning, worker, phase
and cache costs. These are new trials on known panels.
