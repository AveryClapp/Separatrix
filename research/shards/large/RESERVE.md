# D52 and D53 · a shared queue for one file

Freeze both trials before measurement. The D51 family queue nearly
eliminated worker finish gaps, but each worker collected everything.
Test whether a small shared queue absorbs load uncertainty with less
duplicate collection.

Choose one file using source protocol durations only. In each scenario
subtract its longest test from its total, then take the minimum across
scenarios. Subtract 100 µs per item for two extra collections. Choose
the maximum score, breaking ties by manifest order. The subtraction
discounts work that cannot move once the slowest item begins. This
heuristic does not guarantee a balanced finish. Always select one file.
Apply D40's scenario placement to all other files, which stay intact.

Each worker runs its private files in manifest order, then pulls from
the shared file using D48 novelty batches on the first observation.
End fixture scope between private work and the first claim. Replicas
must agree on the ordered shared queue. Require exact ownership,
order, coverage, verdicts and claim logs, independent serial references,
upstream skips and three isolated workers. Reject unexpected failures.
No known failure is designated.

Compare D36's six controls then D46 joint_one, D48 novelty, fixed
(the same three-scenario route with cyclic assignment inside the
shared file), reserve_one (first observation for all choices) and
reserve (three scenarios for file choices). Use seven shuffled blocks.
Charge preparation, routing, publication, planning, claims, execution
and checks. First use adds full profile loading and reconstruction.
Scratch adds one source job for joint_one, novelty and reserve_one,
three for other profiled methods, none for bytes or cyclic. Require
four wins and at least 5% lower paired median warm wall against all
controls to favor reserve on each panel. Also compare both reserve
policies with individual hybrid and novelty.

* D52 uses D51's known SciPy 1.16.0 → 1.17.0 transfer, seed 2077.
* D53 uses the D44R NumPy panel including the masked-records worker
  import. Use 2.3.2 → 2.3.3 with SciPy 1.15.2 fixed and D22's other
  pins, seed 2078. The target release is new. Keep all parameters
  fixed after D52.
