"""D115. Discover only changed call failures on the new datetime panel."""

import json
import os
import subprocess
import sys
import sysconfig
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from .dependency import PINS
from .forward import calibrate
from .learn import encode
from .run import DATETIME_PANEL as PANEL
from .run import FRESH_PANEL, ROOT, execute

OLD = {**PINS, "python-dateutil": "2.9.0.post0"}


def changed(source, outcomes, *, extended=False, panel=PANEL):
    if len(source["ids"]) != len(outcomes) or len(source["outcomes"]) != len(outcomes):
        raise ValueError("Missing verdicts")
    failures = []
    errors = []
    for node, old, new in zip(source["ids"], source["outcomes"], outcomes):
        if old == new:
            continue
        if extended:
            if old != [
                [phase, "passed", False] for phase in ("setup", "call", "teardown")
            ]:
                raise ValueError("Unexpected source phases")
            if new == [["setup", "failed", False], ["teardown", "passed", False]]:
                errors.append(node)
                continue
        if ["call", "passed", False] not in old or new != [
            ["call", "failed", False] if p == ["call", "passed", False] else p
            for p in old
        ]:
            raise ValueError(f"Unexpected verdict drift for {node}")
        failures.append(node)
    if extended and panel == PANEL and (len(failures), len(errors)) != (133, 44):
        raise ValueError("Failure count drift")
    return failures, errors


def discover(base, source, extended, panel=PANEL):
    report = base / "oracle.json"
    report.write_text("null")
    pkg = Path(sysconfig.get_path("platlib")) / panel[0]
    env = dict(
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
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "--tb=short",
        "--disable-warnings",
        "-p",
        "no:cacheprovider",
        "-p",
        "research.shards.large.plugin",
        "-p",
        "research.shards.large.fft_seed",
        "--rootdir",
        pkg,
        *[pkg / f for f in panel[1]],
    ]
    proc = subprocess.run(
        cmd, check=False, cwd=base, env=env, capture_output=True, timeout=180
    )
    if proc.returncode not in (0, 1):
        raise RuntimeError(proc.stdout[-600:], proc.stderr[-300:])
    raw = json.loads(report.read_bytes())
    phases = {}
    for n, p, outcome, xfail, _ in raw["reports"]:
        phases.setdefault(n, []).append([p, outcome, xfail])
    if raw["ids"] != source["ids"] or list(phases) != source["ids"]:
        raise ValueError("Serial ID drift")
    ref = {"ids": source["ids"], "outcomes": list(phases.values())}
    failures, errors = changed(source, ref["outcomes"], extended=extended, panel=panel)
    if [n for n, _ in raw.get("setup_failures", [])] != errors:
        raise ValueError("Serial setup drift")
    if [n for n, _ in raw.get("failures", [])] != failures or proc.returncode != int(
        bool(failures or errors)
    ):
        raise ValueError("Serial failure drift")
    repeat = execute(base, panel, reference=ref, feedback_start=clock())
    return {**ref, "repeat": repeat, "failures": failures, "errors": errors}


def check_index(source):
    from .learn_report import archive

    prior = archive("index")["source"]
    if any(source[k] != prior[k] for k in ("ids", "outcomes")):
        raise ValueError("Index baseline drift")


def main(folder, extended, panel=PANEL):
    pins = {p: version(p) for p in PINS}
    if pins not in (OLD, PINS):
        raise ValueError("Package drift")
    folder.mkdir(exist_ok=True)
    path = folder / ("source.json" if pins == OLD else "target.json")
    if path.exists():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        base = Path(tmp)
        result = (
            calibrate(base, panel)
            if pins == OLD
            else discover(
                base, json.loads((folder / "source.json").read_bytes()), extended, panel
            )
        )
    if panel == FRESH_PANEL and pins == OLD:
        check_index(result)
    print(len(result["ids"]), len(result.get("failures", [])))
    with path.open("xb") as f:
        f.write(encode({"packages": pins, **result}))


if __name__ == "__main__":
    main(
        Path(sys.argv[1]),
        sys.argv[2:] in (["--extended"], ["--index"]),
        FRESH_PANEL if sys.argv[2:] == ["--index"] else PANEL,
    )
