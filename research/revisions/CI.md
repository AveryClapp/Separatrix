# Separatrix revision CI

Use this for a deterministic, standalone C or C++ executable that accepts
one command-line string and exits successfully. Pick nearby inputs that
matter to the application. For example, put the two sides of a pricing
threshold in a pair. Both versions must accept every argument. The
[example corpus](pairs.json) covers six paths in [pipeline.c](pipeline.c).

## Reproduce a change locally

From the repository root with LLVM 21 and matching clang and clang++ on
PATH, run the following. The example changes a single threshold in a
temporary build file. It leaves the experiment sources intact.

```sh
cmake -S . -B build -DLLVM_DIR="$(llvm-config --cmakedir)"
cmake --build build --parallel 2
export CC=clang CXX=clang++
sed 's/x < 5)/x < 6)/' research/revisions/pipeline.c > build/head.c
python3 -m separatrix.revisions research/revisions/pipeline.c build/head.c \
    --pairs research/revisions/pairs.json --json build/report.json \
    --markdown build/report.md
```

This example changes stdout for zero-based pairs 4 and 5. Their shared
argument is 5. The mean signed shift for decide0 cancels, but mean absolute
shift records movement. Run the same command with these optional flags:

- `--plan-only` compiles both files and executes only the baseline. Use
  `plan.order` as zero-based pair indices in an external runner.
- `--experimental-cut` includes baseline neighbors selected by the cut.
  In the example it adds adjust0. See the [negative result](RESULTS.md)
  before interpreting this as a scheduling improvement.

## GitHub Actions

The [repository workflow](../../.github/workflows/revisions.yml) compares
the tracked pipeline in a pull request with its base SHA, or on push with
the previous tip. Manual runs compare HEAD with its first parent. It also
runs the solver and changed-output integration tests. A change outside
pipeline.c can produce an all-zero report. The workflow does not scan
every source file in a project.

To use the composite action elsewhere, check out both revisions. The example
expects a self-contained `sample.c` and a JSON array of string pairs such
as `[["3","4"],["4","5"]]`. Both revisions run against the same corpus.
Keep normal tests in their own job. The optional report can use
`continue-on-error` if an unavailable toolchain should have no effect on CI.

```yaml
name: Paired traces
on: pull_request
permissions:
  contents: read
jobs:
  report:
    runs-on: ubuntu-26.04
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v6
        with:
          ref: ${{ github.event.pull_request.base.sha }}
          path: base
          persist-credentials: false
      - uses: actions/checkout@v6
        with:
          ref: ${{ github.event.pull_request.head.sha }}
          path: head
          persist-credentials: false
      - name: Install missing LLVM tools
        run: |
          if ! command -v llvm-config-21 || ! command -v clang-21; then
            sudo apt-get update
            sudo apt-get install -y llvm-21-dev clang-21
          fi
      - uses: AveryClapp/Separatrix@7b2d1778da5d5e8134d08963d677d9c6862217b9
        id: comparison
        with:
          base: base/sample.c
          head: head/sample.c
          pairs: base/pairs.json
      - uses: actions/upload-artifact@v6
        with:
          name: paired-traces
          path: ${{ steps.comparison.outputs.report }}
```

The action compiles and executes repository code. Use disposable hosted
runners with read-only permissions and no secrets. Never run untrusted
heads in a privileged workflow. For local use, run only code you trust.
The JSON includes function names and pair indices. It omits raw traces,
arguments and stdout. Review artifact visibility before enabling uploads.

## Reading the report

- **Output changes** list pair indices with at least one byte-level stdout
  difference. A deliberate specification change can also cause this.
- **Sensitivity** uses local bucketed edge differences divided by union mass
  within each build. Functions align by exact symbol. A change in a callee's
  outgoing edge can reflect its return into a changed caller. Inspect both.
  Read signed intervals as descriptive paired resampling, especially when
  neighboring pairs reuse an input. Added and removed functions are separate.
- **Scheduling** hashes debug-free function IR and ranks pairs using baseline
  sensitivity in changed functions. Ties use a seeded shuffle. With no
  reached changes the runner preserves input order. SHA-256 here identifies
  text changes. Changes to globals, metadata and unnamed constants can
  evade or disturb these hints. A hash match never suppresses a test.
- **Cut** pins changed baseline symbols to the source. Every selected
  function costs 45. Cutting a connection costs up to 100 according to its
  observed transition frequency. A residual breadth-first search finds the
  smallest minimum source side. Adjacency can reflect execution order alone.
- **Runs** reuse each distinct argument once per revision, launch up to four
  workers in priority order and restore corpus order for reporting.
  An invalid trace, timeout, failed build or nonzero program exit is an
  execution error. Findings alone do not change the exit code.

## Limits

The collector uses unoptimized, single-translation-unit Clang IR and the
existing basic-block runtime. It assumes deterministic, single-threaded
targets with bounded output. Numeric block IDs never cross builds. There is
no semantic alignment for renames, general build-system support, or proof
that an unchanged trace implies correct output. The pilot measured ordering
under equal pair cost. Profiling, compilation and parallelism all affect
wall time.
