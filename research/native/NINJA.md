# D14 · change only declaration order under Ninja

After D13, test the cheaper heuristic with Ninja 1.13.2 as the only
executor. Its [ready queue](https://github.com/ninja-build/ninja/blob/v1.13.2/src/graph.h)
uses lower edge IDs to break equal critical-path weights. Measure the actual
start intervals. Do not assume future Ninja releases use the same tie rule.

Use all five D11/D13 target releases and their identical test contracts.
Generate the same flat graph with compile statements in lexical, seeded
random or decreasing source byte order. Keep the link inputs lexical,
including for shuffled graphs. No command, flag, dependency or target
changes. Four workers, fresh roots, no cached objects or histories.
Use seven blocks per project, seed 2037 for method order and 2038 for
object shuffles in project then block order. Time scheduling and rewriting
the graph for all arms in addition to D11/D13 wall time. Include the cost
of stat calls for size. Exclude source preparation and graph template
generation. External validation must match all archived target digests.
Immediately rerun Ninja and require no additional actions and identical
binary bytes. Report no-op wall separately.

Primary comparison is lexical / size per project. Also report shuffle /
size and seven-block ranges. Require a strict median win and majority of
wins against both controls in each project to generalize to this panel.
These are previously measured projects. Report losses and avoid modifying
the repository's default build.
