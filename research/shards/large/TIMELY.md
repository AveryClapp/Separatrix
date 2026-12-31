# D172–173 · schedule imports against uncertain deadlines

D168's two-pass quorum rule linked only 51 of 114 extra modules
at the median. Its core usually had just a few collisions. Test
whether to interleave the two passes. Use D168 for development
and NetworkX as a second workload. Both releases are known.

## Theory fixed before new runs

Use the identical D168 quorum set. Let r be a module's one-based
rank in the entire source bytecode creation order and s its
bytecode size. Approximate import deadlines by floor(r times v)
unit validation slots. Compare a point estimate of v = 3/5 to a
range [2/5, 3/5]. These endpoints bracket roughly 311 core and
425 quorum attempts in the 745-file D168 example. This is a
stress range chosen after observing D168. Charge one slot per
attempt. Value timely publication at s times the number of source
workers observing the module at session end, floored at one.

Maximize worst-case total value meeting deadlines. The earliest
deadlines occur simultaneously at 2/5 and are therefore sufficient
for the interval. Scan in deadline order. Insert each candidate
in a min-heap and discard the least valuable when the heap exceeds
the current deadline. Ties drop later imports first. The prefix
constraints are nested. At overflow, every feasible subset must
omit at least one of the current items. Removing the cheapest
preserves all earlier constraints and maximizes retained weight
for that capacity. Equivalently these are unit jobs in a laminar
matroid. Process retained modules in source order, then all
deferred modules in source order. Never skip validation.

To bound reordering from the directory optimization, give the
restorer consecutive batches of 16 in each pass. Within a batch
an attempt can move by up to 15 positions. This implementation
approximates the unit-slot schedule. The deadline result concerns
only the surrogate, without runtime or collision guarantees.

## Evaluation

Use fresh seven-block D168 and D169 protocols with seeds 10172
and 10173. Keep serial full as the eligibility reference and
quorum as the original two-pass control. Compare merge (source
order without deadlines), point and robust with identical batching.
Use fixture priority on Index, elastic placement on NetworkX and
individual hybrid with robust on each. Keep coordinator receipt
and full verdict checks on Index. Charge all planning. Require
at least four wins and 2% paired target savings against quorum,
merge and point, 5% against hybrid and 5% earlier failed call
receipt against each on Index. Report negative results and
collision counts. A link alone does not establish a cache hit.
