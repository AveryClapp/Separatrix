# D1 results · one six-route pipeline

Protocol [4763bfc](https://github.com/AveryClapp/Separatrix/blob/4763bfc/research/revisions/PROTOCOL.md)
and implementation [3bc8139](https://github.com/AveryClapp/Separatrix/tree/3bc8139)
preceded scoring. Run on macOS arm64 with Clang/LLVM 21.1.8 at -O0,
Python 3.9.6. [Full measurements](results.json) include each aligned function,
signed resampling interval, region membership and per-edit hit probabilities.

## Paired diagnostic passed its pilot criterion

The identical rebuild yielded zero change. All 18 regression variants changed
stdout and all 18 controls preserved it over the 102 distinct arguments.
Max mean absolute response change achieved **0.841 AUROC**. Both maximum
head sensitivity and maximum function reach-rate change scored 0.500.
The 95% route-bootstrap intervals for the respective improvements were
[0.122, 0.551] and [0.239, 0.434]. These six routes share one pipeline.
No production accuracy or classification threshold follows from this pilot.

At a threshold of any movement, six of six redundant-branch controls light
up, and three of six arithmetic regressions are invisible. The other three
arithmetic edits cross a downstream branch in finalize. Output changes still
need independent assertions. The shared topology makes function reach a
particularly weak control here.

## Graph cut failed its pilot criterion

Expected fraction of the 18 regression edits detected by at least one pair,
averaged over uniform tie breaking. The two runs per pair are charged equally.
The table excludes the one-time cost of profiling the base.

| Pairs | Uniform | Changed coverage | Changed sensitivity | Cut sensitivity |
|---:|---:|---:|---:|---:|
| 1 | 4.69% | 28.12% | 66.67% | 66.67% |
| 4 | 16.60% | 59.69% | **77.24%** | 74.30% |
| 8 | 28.79% | 83.08% | 89.19% | 87.74% |

At four, the cut gained 14.62 percentage points over changed coverage
[9.47, 20.38] and lost 2.94 points against the no-cut score
[−4.94, −0.93]. Every changed hash identified the intended decision
function. Every cut added exactly its adjustment helper. For boundary and
value edits both sensitivity methods achieved 100%. For rare changes the
extra helper diverted tests, reducing detection from 31.72% to 22.91%.
Changed coverage alone reached 41.67% on that class.

Decision: report paired scores descriptively. Keep the cut opt-in for research.
Run the whole test suite regardless of ranks. No automatic gating or skipping.

## Reproduce

From the root, build the analyzer as in the README, put matching LLVM 21
clang and clang++ on PATH, then run:

```sh
python3 -m unittest separatrix.test.test_revisions
CC=clang CXX=clang++ python3 -m research.revisions.experiment
```

The experiment regenerates results.json. A different compiler or platform
may produce different control flow. Compare like toolchains within a run.

## D2 replication · neither criterion passed

[Design](REPLICATION.md) fixed at e855ece, [harness](replication.py) at
735da96. Same toolchain. Run `CC=clang CXX=clang++ python3 -m research.revisions.replication`.
[Full D2 measurements](replication.json) include all 24 edits and the zero
rebuild. All twelve regressions changed output and all twelve controls
preserved it over all 65 arguments.

Paired AUROC dropped to **0.569**. Head-only AUROC was 0.542 and coverage
change was 0.500. The respective improvement intervals were
[−0.063, 0.125] and [0.063, 0.125]. All six arithmetic changes scored
exactly zero despite changing results on 9 to 40 pairs. Every redundant
branch scored above zero. This is a concrete observational limit. A trace
cannot tell two executions apart if only the computed value differs.

| Pairs | Uniform | Changed coverage | Changed sensitivity | Cut sensitivity |
|---:|---:|---:|---:|---:|
| 1 | 26.17% | 26.17% | 92.05% | 92.05% |
| 4 | 56.90% | 56.90% | 99.55% | 99.55% |
| 8 | 69.80% | 69.80% | 99.9994% | 99.9994% |

All 24 cuts selected only the edited function. Thus their estimated marginal
benefit over local prioritization is exactly zero here. At four pairs the
gain over coverage was 42.66 points [27.88, 56.85]. These constructed
boundary and one-arm value edits favor sampling existing branch transitions.
D1's rare-change result shows why untested inputs cannot be declared safe.

**CI decision.** Display observed sensitivity changes and stdout disagreements
separately. Do not turn scores into a probability of failure. Expose the cut
only as an optional experiment. The promising follow-up is testing local
sensitivity as an ordering heuristic on independently authored changes with
a real cost model. Neither study measures elapsed-time savings.
