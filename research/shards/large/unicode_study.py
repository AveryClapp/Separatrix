"""D156. Serial released-wheel control for the D144 and D154 stops."""

import gzip
import json
import os
import subprocess
import sys
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import live
from .run import ROOT

HERE = Path(__file__).parent
FILE = "tests/base/test_unique.py"
FOCAL = FILE + "::test_unique_bad_unicode"
RELEASES = {"source": "2.3.2", "target": "2.3.3"}
SCOPES = {"function": FOCAL, "file": FILE}


def design():
    rng = Random(10156)
    for _ in range(14):
        order = [(side, scope) for side in RELEASES for scope in SCOPES]
        rng.shuffle(order)
        yield from order


def references():
    data = live.archive("mixed")["history"]
    result = {}
    for key, scope in set(design()):
        ref = data[key]
        selected = {
            node: phases
            for node, phases in zip(ref["ids"], ref["outcomes"])
            if node.startswith(SCOPES[scope])
        }
        if len(selected) != (2 if scope == "function" else 448) or any(
            FOCAL + f"[{kind}]" not in selected for kind in ("index", "series")
        ):
            raise ValueError("Reference population drift")
        result[key, scope] = selected
    return result


def observe(side, scope, expected):
    env = ROOT / "build" / ("series-" + RELEASES[side])
    package = env / "lib/python3.12/site-packages/pandas"
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        report = Path(tmp) / "report.json"
        report.write_text("null")
        settings = dict(
            os.environ,
            PYTHONPATH=str(ROOT),
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
            PYTHONDONTWRITEBYTECODE="1",
            PYTHONHASHSEED="0",
            PYTEST_ADDOPTS="",
            D22_REPORT=str(report),
            OPENBLAS_NUM_THREADS="1",
            OMP_NUM_THREADS="1",
            VECLIB_MAXIMUM_THREADS="1",
        )
        cmd = [
            env / "bin/python",
            "-m",
            "pytest",
            "-q",
            "--tb=short",
            "--disable-warnings",
            "-p",
            "no:cacheprovider",
            "-p",
            "research.shards.large.plugin",
            "--rootdir",
            package,
            package / SCOPES[scope],
        ]
        start = clock()
        proc = subprocess.run(
            cmd, cwd=tmp, env=settings, capture_output=True, timeout=90, check=False
        )
        elapsed = clock() - start
        if proc.returncode not in (0, 1):
            raise RuntimeError(proc.stdout[-800:], proc.stderr[-400:])
        raw = json.loads(report.read_bytes())
        phases = {}
        for node, phase, outcome, xfail, _ in raw["reports"]:
            phases.setdefault(node, []).append([phase, outcome, xfail])
        if list(phases) != raw["ids"] or list(phases) != list(expected):
            raise ValueError("Serial population drift")
        return [side, scope, elapsed, proc.returncode, list(phases.values())]


def render(rows):
    refs = references()
    if len(rows) != 56:
        raise ValueError("Incomplete diagnostic")
    totals = {key: [] for key in refs}
    for (side, scope), (a, b, elapsed, code, observed) in zip(design(), rows):
        expected = refs[side, scope]
        if (
            (a, b) != (side, scope)
            or type(elapsed) is not int
            or elapsed <= 0
            or len(observed) != len(expected)
        ):
            raise ValueError("Diagnostic block drift")
        failures = []
        failed = False
        for (node, reference), actual in zip(expected.items(), observed):
            if [p[0] for p in actual] not in (
                ["setup", "call", "teardown"],
                ["setup", "teardown"],
            ) or any(
                status not in ("passed", "skipped", "failed") or type(xfail) is not bool
                for _, status, xfail in actual
            ):
                raise ValueError("Phase drift")
            failed |= any(p[1] == "failed" for p in actual)
            if actual != reference:
                failures.append(node)
        if code != int(failed):
            raise ValueError("Exit status drift")
        totals[side, scope].append((elapsed, failures))
    print("""# D156 · serial uniqueness checks

Fourteen fresh processes per cell. Wall includes interpreter startup.

| Release | Scope | Cases per job | Median ms | Jobs differing | Cases differing |
|:--|:--|--:|--:|--:|--:|""")
    for key in sorted(totals):
        times, changes = zip(*totals[key])
        print(
            f"| {RELEASES[key[0]]} | {key[1]} | {len(refs[key])} | {median(times) / 1e6:.2f} | {sum(map(bool, changes))} | {sum(map(len, changes))} |"
        )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        refs = references()
        for release in RELEASES.values():
            env = ROOT / "build" / ("series-" + release)
            actual = subprocess.check_output(
                [
                    env / "bin/python",
                    "-B",
                    "-c",
                    'from importlib.metadata import version; import platform; print(platform.python_version(),version("pytest"),version("pandas"))',
                ],
                text=True,
            ).split()
            if actual != ["3.12.16", "8.3.5", release]:
                raise ValueError("Environment drift")
        path = Path(sys.argv[1])
        with path.open("x") as out:
            rows = []
            for side, scope in design():
                rows.append(observe(side, scope, refs[side, scope]))
            json.dump(rows, out, separators=(",", ":"))
    else:
        rows = json.loads(gzip.decompress((HERE / "unicode.json.gz").read_bytes()))
    render(rows)
