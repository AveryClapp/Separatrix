# D15 · a held-out CMake project with incremental rebuilds

Freeze before compiling. Use json-c 0.18 at 41a55cfcedb54d9c1874f2f0eb07b504091d7e37.
Use its own CMake Release static build and Ninja with four workers, applications
and warnings-as-errors disabled. Build and run five upstream CTest targets
for comparison, deep copying, integer addition, object iteration and visits.
Run tests serially because the shell harness shares scratch files. Exclude
one-time source extraction and CMake configuration. Measure configuration
separately. Use upstream fixture checks and additionally compare all five
executable byte strings across methods and transitions.

Use seven randomized blocks (seed 2039) with the original graph, shuffled
library object declarations (seed 2040) and descending source size.
Move only intact independent json-c C compile stanzas. Preserve link order,
dependencies, test rules and flags. Charge read, planning and writing to
the two alternative policies. Baseline needs no graph rewrite. Reset
objects, build log and dependency log per method and block. Retain Ninja
state across four transitions within each method:

1. Cold build
2. No changes
3. Touch json_object.c
4. Touch json_object.h

The last two are controlled timestamp invalidations, not code changes.
Do not skip tests. Measure each build and CTest wall separately, log all
actions and require identical action sets and five passing tests at every
step. Primary endpoint is median paired total sequence wall ratio versus
the unmodified project. Require a strict majority of wins and a median
ratio above one. Report cold and warm separately and retain negative results.
