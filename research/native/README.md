# D8 · native build profiling

[Design](PROTOCOL.md) · [Projects](projects.json) · [Per-stage timings](TABLES.md) · [Raw observations](results.json)

## Replay

From the repository root, run on a disposable local machine with Git, Apple
Clang 21, Ninja 1.13.2 and ccache 4.14.4 on PATH. The benchmark fetches
pinned upstream sources, compiles and executes code. Use an environment
without credentials, custom compiler overrides or ccache configuration.
The reference ccache came from the [Darwin release](https://github.com/ccache/ccache/releases/tag/v4.14.4).
Independent cache directories are deleted after each block.

```sh
python3 -m research.native.run build/native/new.json
python3 -m research.native.report build/native/new.json
```

To verify the archived data offline without a compiler or third-party code:

```sh
python3 -m unittest research.native.test_native
python3 -m research.native.report | diff - research/native/TABLES.md
```

The benchmark generates equivalent local Ninja graphs for 16 zlib, 6 LZ4
and 33 Lua translation units, including each driver. It omits Lua internal
test support and the amalgamated alternative. No upstream source is vendored.
Use [Ninja's build log](https://ninja-build.org/manual.html) for per-action
durations. The ccache and overlay graphs use [ccache](https://ccache.dev/manual/4.14.4.html)
for every compiler invocation. Each method relinks with Clang as needed.

The four-entry overlay hashes all declared inputs, including the graph, and
retains successful executable bytes in a resident controller. It leaves the
underlying Ninja build tree private and unchanged on hits. Every method
materializes a fresh executable at the same relative path and runs it. Byte
comparisons and Ninja log parsing happen after the timer. Team-wide caches,
fresh CI machines, cleaning, checkout time and general artifact directories
are outside this study. The fixed test examples do not exercise all features.

Only use this prototype with a complete frozen input list, isolated build
directory and invariant compiler, SDK, environment and paths. Update the
context on any change outside the input list. There is no automatic discovery
of hidden dependencies. The overlay bypasses the original build on a hit,
so it cannot reproduce side effects or additional outputs. It always reruns
the executable. Real CI checks are unchanged.

## D8 result

The local win criterion failed. Median total ratios over Ninja plus ccache
were 1.048 for zlib, 1.029 for LZ4 and 0.995 for Lua. Omitting the two
return steps gave 0.981, 0.992 and 0.942. This omission is an accounting
check only. It retains the build state caused by the intervening steps.

State matters. On the Lua optimization rollback, restoring the final artifact
took 57.72 ms end to end versus 134.00 ms with ccache. It left Ninja's private
objects optimized for size. The subsequent novel edit ran 33 compiler actions
and a link, compared with one compiler action and a link in the baseline.
The overlay took 194.69 ms versus 144.66 ms on that edit. A cache can move
cost into a later build. This observation motivates testing separate build
directories per configuration.

The initial run passed artifact and output comparisons but lost ten sets of
Lua action timings after log compaction. The corrected rerun counted process
progress lines. All 360 rerun observations passed the action audit. Child
block-I/O counters returned zero on this platform. They do not establish
zero I/O. Wall times cover complete dispatch in a resident controller.

## D9 · forward-only interpreter history

[Plan](HISTORY.md) · [Measured stages](FORWARD.md) · [Records](history.json)

Build six consecutive Lua revisions in order. Every method executed three
concurrent upstream scripts per revision, yielding 270 successful script
executions. All 90 builds agreed on delivered bytes and script output at
each respective commit. Only the manual-only edit reused the final artifact.
With code changes alone the median paired Ninja / overlay ratio was 0.875.
The ratio against Ninja with ccache was 0.989. This refutes a blanket speed
advantage here. D9 uses in-place execution, which removes delivery copying
but changes the timing contract from D8.

```sh
python3 -m research.native.history build/native/forward.json
python3 -m research.native.forward_report build/native/forward.json
python3 -m research.native.forward_report | diff - research/native/FORWARD.md
```

## D10 · configuration isolation

[Plan](CONFIGS.md) · [Matched comparisons](ISOLATION.md) · [Raw results](configs.json)

Keeping one object tree per optimization level eliminated the delayed bulk
recompile. Every second-banner edit required one compile and one link.
Ninja without ccache was the fastest baseline by median sequence time
for each project. Adding the final artifact cache to plain Ninja yielded
1.039× (zlib), 1.040× (LZ4) and 1.017× (Lua) paired median ratios. The LZ4
range crossed 1. The results depend on returning to identical inputs.
The overlay with ccache still lost to plain Ninja on all three medians.

```sh
python3 -m research.native.run build/native/configuration.json --isolated
python3 -m research.native.config_report build/native/configuration.json
python3 -m research.native.config_report | diff - research/native/ISOLATION.md
```

The replay requires a matching compiler and SDK because it checks the
archived D8 artifact digests. The storage columns include each method's
private trees and ccache files where relevant. Artifact bytes exclude the
controller's interpreter, keys and other overhead.

## D11 · scheduling cold builds

[Plan](ORDER.md) · [Stage profiles](COLD.md) · [Action records](order.json)

Using calibrated compile durations from D8, longest-first beat a lexical
submission order in six of seven blocks for zlib and Lua. Its median paired
speedups against fresh Ninja were 1.109× and 1.184× respectively. LZ4 was
near parity at 1.004×. Its longest task occupied nearly the whole compile
span, leaving little opportunity to improve the schedule with four workers.

The custom runner builds every object and uses a resident thread pool per
build. It does not provide Ninja's incremental dependency database. The
comparison to lexical order isolates dispatch order more closely. Fresh
Ninja did not have access to the prior timing records used by the scheduler.

```sh
python3 -m research.native.order build/native/ordered.json
python3 -m research.native.order_report build/native/ordered.json
python3 -m research.native.order_report | diff - research/native/COLD.md
```

## D12 · give both schedulers the same earlier release

[Design](TRANSFER.md) · [Paired comparisons](MATCHED.md) · [Raw records](transfer.json)

Each block built an older release once. A clean Ninja directory received
its actual log. The custom scheduler read the same log to order cold tasks.
Ninja controlled how it used that information. The comparison also includes
process dispatch and dependency handling differences. D11's lexical
control helps separate scheduling from those implementation differences.

On zlib and Lua, the custom runner finished first against informed Ninja in
seven of seven blocks each. Paired median ratios were 1.114 and 1.163.
On LZ4 it won three of seven, with a ratio of 0.999. Charging a calibration
run to both informed policies reduced the first two ratios to 1.054 and
1.072. Buying a separate profile solely to accelerate one build lost to
fresh Ninja on every project. Use existing history where available.

```sh
python3 -m research.native.transfer build/native/releases.json
python3 -m research.native.transfer_report build/native/releases.json
python3 -m research.native.transfer_report | diff - research/native/MATCHED.md
```

The release digests are toolchain-specific. Prior snapshots are downloaded
under build/native. No timing profile permits omission of a compile or test.

## D13 · two new repositories

[Design](HOLDOUT.md) · [Release pins](holdout.json) · [Paired results](UNSEEN.md) · [Raw records](holdout-results.json)

For libyaml and libpng, the prior-release ordering beat Ninja given the same
log in all seven blocks per project (1.246× and 1.077×). Ordering by current
source bytes also beat fresh Ninja in all seven blocks each (1.229× and
1.108×). The two custom orders were within 1% of each other on paired median
time. Paying for an extra build solely for calibration lost in every block.

Each method compiled and linked from scratch. The libyaml driver had to
report a successful parse. The libpng driver had to report success and
write a PNG. Executable, stdout, stderr and any output image matched byte
for byte across all five methods and all blocks for the target release.
These are single-machine comparisons against small flat build graphs.
The custom controller does not maintain a Ninja dependency database.

```sh
python3 -m research.native.holdout build/native/new-holdout.json
python3 -m research.native.holdout_report build/native/new-holdout.json
python3 -m research.native.holdout_report | diff - research/native/UNSEEN.md
```

Use the D8 host requirements plus the system zlib SDK. No compiler cache
is used in D13. Run the measurement on a trusted disposable machine.

## D14 · native Ninja declaration order

[Design](NINJA.md) · [Paired results](DECLARATIONS.md) · [Raw action clocks](declarations.json)

The same Ninja binary executes each build. For these flat generated graphs,
only the order of compile declarations varies. Link order, flags, inputs
and dependency handling stay fixed. All three arms pay to read and rewrite
the template graph. The second invocation must leave the action log and
executable unchanged. Its time is separate from the cold-build endpoint.

```sh
python3 -m research.native.ninja_order build/native/declaration-run.json
python3 -m research.native.ninja_report build/native/declaration-run.json
python3 -m research.native.ninja_report | diff - research/native/DECLARATIONS.md
```

For a generator that already emits independent object rules, the reusable
helper takes relative source paths and a source directory. Apply it only to
the order of declarations. Keep link inputs in the original order.

```python
from pathlib import Path
from separatrix.scheduling import largest_sources_first

ordered = largest_sources_first(["foo.c", "bar.c"], Path("src"))
```

The benchmark rewriter is specific to its own template. Do not use it to
parse arbitrary build files. A different Ninja version, dynamic dependencies,
warm history, generated sources or nested targets can change execution order.

The all-project criterion failed. LZ4's largest file was already starting
at time zero in the lexical graph and size ordering won only two blocks
against each comparator. Lua's largest source moved from a median 396 ms
to 0 ms. Its 1.142× advantage over lexical order narrowed to 1.009× over
shuffling. Libpng beat both controls in all seven blocks. The comparison
does not establish a general win against a project's own build system.

## D15 · unmodified upstream baseline

[Protocol](CMAKE.md) · [Paired timings](UPSTREAM.md) · [Records](cmake-results.json)

The pinned json-c CMake project supplied its own graph and five test
drivers. Reordering independent library declarations by source size
achieved 1.016× over the stock sequence in six of seven blocks by win
count. The effect was small and the range included a loss. Serial test
wall time exceeded build time in each baseline transition. The warm
rebuild stimuli were timestamp changes, not semantic source edits.

The first inspection of the test wrapper suggested shared scratch files,
so D15 kept the preregistered serial CTest setting. A closer inspection of
test-defs.sh showed that it changes to a per-test directory before copying
fixtures. Parallel CTest is a relevant stronger baseline.

```sh
python3 -m research.native.cmake_panel build/native/local-cmake.json
python3 -m research.native.cmake_report build/native/local-cmake.json
python3 -m research.native.cmake_report | diff - research/native/UPSTREAM.md
```

Run in an isolated CPython 3.12 environment with CMake, CTest, Ninja and
Clang. The graph adapter checks a pinned template, not arbitrary projects.
The first attempt stopped at a CTest summary wording difference after
five passing tests. The completed replay validates individual passing
test names and return codes. Configuration is reported separately.

## D16 · stronger CTest baseline

[Design](PARALLEL.md) · [Results](WORKERS.md) · [Records](parallel.json)

On the same five json-c tests, using four CTest workers with the original
build graph yielded 1.661× relative to serial CTest across the full sequence.
All seven blocks favored parallel testing. This gain belongs to CTest.
Size ordering on top of four workers yielded a further 1.034× paired
median relative to the original parallel graph and won six of seven blocks.
The range includes a slowdown. The sequence excludes one-time configuration.

All 560 individual test executions passed. The runner removed stale output
files before each dispatch and compared the five new output files and five
executable byte streams across all arms. The first five digests are the
executables, the next five are fixture outputs, both in TESTS order. Only
the selected upstream scripts were exercised. Do not extrapolate this
concurrency setting to tests with shared mutable state.

```sh
python3 -m research.native.cmake_panel build/native/local-workers.json --parallel
python3 -m research.native.parallel_report build/native/local-workers.json
python3 -m research.native.parallel_report | diff - research/native/WORKERS.md
```
