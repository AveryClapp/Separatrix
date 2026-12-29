"""Run the historical triplets and measure orderings in isolated pytest processes."""
import json
import os
import subprocess
import sys
from time import perf_counter_ns as clock

from .prepare import CASES, ROOT, WORK


def invoke(name, version, mode="check", policy="original", seed=0):
    """Return the first failed call timestamp relative to process launch."""
    directory = WORK / name
    target = directory / version
    spec = CASES[name]
    result = directory / "last.json"
    result.unlink(missing_ok=True)
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(map(str, [target / "src", ROOT])),
               PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONDONTWRITEBYTECODE="1",
               PYTEST_ADDOPTS="", PYTHONHASHSEED="0", TZ="UTC", D3_MODE=mode,
               D3_POLICY=policy, D3_SEED=str(seed), D3_RESULT=str(result),
               D3_CACHE=str(directory), D3_MODULE=str(target / "src" / spec["module"]))
    command = [sys.executable, "-m", "pytest", "-p", "research.history.plugin", "-p", "no:cacheprovider",
               "-q", "--tb=short", "--disable-warnings", spec["test"]]
    if mode == "time":
        command.append("-x")
    log = directory / f"{version}-{mode}.log"
    with log.open("w") as out:
        start = clock()
        proc = subprocess.run(command, cwd=target, env=env, stdout=out, stderr=subprocess.STDOUT, timeout=90)
        elapsed = clock() - start
    data = json.loads(result.read_text()) if result.exists() else {}
    if (proc.returncode != int(version == "bad") or not data.get("ids") or data["invalid"]
            or bool(data["failures"]) != (version == "bad")
            or (mode != "time" and len(data["durations"]) != len(data["ids"]))):
        raise RuntimeError(f"{name}/{version}/{mode} invalid: {data.get('invalid')}, see {log}")
    if mode == "time":
        data["wall_ns"] = data["first"] - start
        data["loop_ns"] = data["first"] - data["loop_start"]
    data["elapsed_ns"] = elapsed
    return data


def validate(name):
    """Establish pass/fail/pass on identical tests before any policy timing."""
    good = invoke(name, "good")
    bad = invoke(name, "bad")
    fixed = invoke(name, "fixed")
    if good["ids"] != bad["ids"] or fixed["ids"] != bad["ids"]:
        raise ValueError(f"{name}: collection drift")
    if len(set(good["ids"])) != len(good["ids"]):
        raise ValueError("Duplicated node IDs")
    print(name, len(good["ids"]), bad["failures"], flush=True)
    return good, bad["failures"]


if __name__ == "__main__":
    for name in CASES:
        validate(name)
