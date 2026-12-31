# D194 · vary width at the head of the peak queue

D190 found all whole-file queues straggled on one pandas file.
This is a targeted repair on a known problem. The three earlier
static profiles show the largest file consumed nearly half
the protocol time and had reasonably even two-way residues.
Freeze before timing.

Keep D187 peak order. For each historical profile use actual
protocol sums for the leader's index residues at widths 1, 2,
3. Use 50 and 500 microseconds per test as two possible file
collection charges. Each stripe pays for whole-file collection.
Let T be total work with one copy, H the leader's collection
cost, and L the largest of the heaviest stripe plus H and the
largest other file including its own collection. Minimize the
maximum over six scenarios of

    max(3L, T + (width - 1)H) / T

with ties favoring fewer copies. This minimizes a normalized
lower bound within a simple model. Actual elapsed time also
depends on process launch, cross-release drift, test interactions
and idle gaps. Use ordinary live claims after each stripe.
D104 and elastic use a single scout profile. Here the goal is
to adapt width with the same three histories already charged to
hybrid, with no extra scout.

Run seven shuffled blocks on D190 with seed 10194. Compare
individual hybrid, whole-file peak, peak with three stripes
and adaptive width. Require four wins and 5% paired median
warm savings against hybrid and whole, plus four wins and
2% against three. Keep the same exact ledgers and calibration
charges. Count planning, collection, phase and process times,
scratch, worker gap and all clock warnings. Report all misses.
