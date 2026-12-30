# D70 · price a file swap without rebuilding its map

D69 measured 222 ms of preparation for refine. Before benchmarking,
replace full scoring of intact neighbors with a two-worker update.
With a fixed total in each endpoint, moving a file changes only
its source and destination loads. A swap is a move of their cost
difference. Precompute three worker excesses at both endpoints
and take the maximum of six updated values for each neighbor.
Keep all tie orders and the same four-step bound. This changes
intact search from cubic to quadratic time per step in the file
count and avoids materializing the neighborhood.

Measure full refine planning, including queue comparisons, against
the D69 implementation using the first prior execution from each
of D66R and D67 and their union, and D55 and D56 and their union.
Require exact route equality throughout. Shuffle the two implementations
within eleven paired blocks per panel using seed 2095 after one
untimed validation each. Report median milliseconds, paired ratios,
ranges and wins. Favor the new implementation if the maps agree,
it wins six blocks and reduces paired median planning time at least
20% on each union. Time planner calls on this host with histories
already loaded. No execution or end-to-end speedup is measured.
