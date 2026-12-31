# Separatrix

A structural testing framework that scores where code is fragile by measuring how much small input perturbations make control flow diverge.

Most testing tools ask "did we execute this code?" Separatrix asks "where does this system amplify small changes into large failures?" It instruments your codebase, generates perturbations, and ranks every function and basic block by how often those perturbations push execution down a different path than baseline.

## Revision CI

Compare a baseline and a candidate on the same nearby inputs. The report
separates changes in control-flow sensitivity from changes in stdout. It
runs all pairs and never fails a build on a score. The optional minimum cut
uses function fingerprints and baseline traces to order the inputs.

[Run the CLI or GitHub Action](research/revisions/CI.md) ·
[Protocol](research/revisions/PROTOCOL.md) ·
[Results and failed replication](research/revisions/RESULTS.md)

Across two small synthetic studies, paired sensitivity scored 0.841 and
0.569 AUROC. Graph-cut ordering lost to or tied local sensitivity. Treat
both as diagnostics. Keep ordinary tests and output assertions.

[Historical test ordering study](research/history/RESULTS.md) · Across four
Python regressions, cached sensitivity ordering found failures 10.4% faster
than collection order but 4.2% slower than shortest-first by geometric mean
wall time. It remains experimental.

## Experimental CI acceleration

[Plan test shards](research/shards/README.md) ·
[Compare scheduling results](research/shards/README.md#scheduling-results) ·
[Inspect the pandas experiment](research/shards/large/PEAK_WIDTH.md)

On 34,671 pandas tests, splitting one expensive file across three
workers gave the fastest median completion time in the final study.
The CLI still defaults to hybrid. The scheduling experiments used
three local workers and checked every test verdict.

[Read the paper](research/paper/study.pdf) · [Audit the evidence](research/paper/README.md) ·
[Try the command cache](research/domains/README.md) · [Run the 1,000× challenge](research/speed/README.md)

Reusing verified outputs reached 2.35× over an eight-step mixed job. Twelve
deterministic commands reached 4.15–7.14× across four projected edit histories.
Unchanged resident repeats exceeded 1,000×. Learned grouping lost to separate
command caches on this host. Use the cache only for pure commands with fixed,
fully specified inputs. Existing CI still runs its checks.

### Native build profiles

[Stage timings](research/native/TABLES.md) · [Forward-only Lua commits](research/native/FORWARD.md) ·
[Cold schedules](research/native/COLD.md) · [Matched prior-release timing](research/native/MATCHED.md)

Profiling real zlib, LZ4 and Lua builds exposed delayed recompilation after
restoring executables. Keeping objects per configuration eliminated that
extra work. With earlier release timings, longest-first compilation beat
Ninja given the same log on zlib and Lua and was near parity on LZ4.
On libyaml and libpng, [source size matched prior timing within 1%](research/native/UNSEEN.md)
on median paired wall time. [Changing only Ninja declaration order](research/native/DECLARATIONS.md)
beat both controls on four of five projects. LZ4 missed the criterion.
On [json-c’s own CMake graph](research/native/WORKERS.md), using four CTest
workers gave a 1.661× median speedup for the selected test sequence.
Size ordering gave a further 1.034× against that parallel baseline.
See the [experiment conditions](research/native/README.md) before applying
the results. No default build or test behavior has changed.

## The core idea

Coverage frequency tells you what ran. Divergence localization tells you what *bends* under pressure.

For each code region, Separatrix scores how much a perturbed corpus shifts its outgoing-edge profile away from baseline. Regions with high divergence scores are the sensitive joints in your code: places where small input changes cascade into different behavior. On Magma fault benchmarks this signal predicts real bug locations better than coverage frequency, and works in cases where spectrum-based fault localization (SBFL) is inapplicable because bugs never surface in observable output.

## Results

Three Magma targets, evaluated as an alignment continuum:

| Target | Divergence AUC | Coverage AUC | Note |
|---|---|---|---|
| lua (LUA001-004) | **0.97** | 0.89 | SBFL inapplicable; bug-blind corpus; trajectory signal wins |
| sqlite3 | **0.61** | 0.47 (below chance) | Diffuse pole: weak corpus-fault coupling, divergence still above chance |
| md4c | top 2% (29/1433 nodes) | n/a | Misaligned pole: input variation concentrates off the fault, matches SBFL rank but doesn't beat it |

The three targets are an ordered axis, not an N-program average. Divergence localization works to the degree the input variation axis overlaps the fault. lua's perturbations bifurcate at faulted debug logic; sqlite's couple only weakly; md4c's pile onto a content-driven hot loop unrelated to the bug. The failure mode is named, not hidden.

## Architecture

```
separatrix/
├── analyzer/    # LLVM pass: builds behavioral graph from IR
├── engine/      # Chaos engine: generates perturbations from graph
├── detector/    # Divergence detector: runs perturbations, scores sensitivity
├── ir/          # Behavioral graph IR: language-agnostic representation
└── cli/         # Entry point: analyze and run commands
```

## Building

The revision studies use LLVM 21, matching Clang, Python 3.9+ and CMake 3.20+.

```bash
git clone https://github.com/AveryClapp/Separatrix
cd Separatrix
cmake -B build -DLLVM_DIR=/path/to/llvm/lib/cmake/llvm
cmake --build build
```

## Usage

```bash
# Instrument a target and build its behavioral graph
separatrix analyze ./your_project

# Run perturbation campaign and generate sensitivity map
separatrix run ./your_project
```

## Status

Research prototype. C/C++ targets via LLVM instrumentation. Validated on Magma libraries.

---

*Named for the set of points in a dynamical system from which small perturbations push trajectories apart: exactly what the tool scores.*
