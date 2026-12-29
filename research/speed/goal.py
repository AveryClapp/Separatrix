"""Resident, serial, shadow-only benchmark. No verdict is used for CI selection."""
import json
import platform
import random
import subprocess
import sys
import tempfile
from hashlib import sha256
from pathlib import Path
from time import perf_counter_ns as clock

from research.history.prepare import CASES, HERE, WORK
from research.history.replay import invoke

METHODS = ("full", "whole", "parts")
NATIVE = {"c": "clang", "rs": "rustc", "js": "node"}
NAMES = (*CASES, *NATIVE)
STEPS = ("cold", "repeat", "break_one", "repeat_failure", "fix_one",
         "break_all", "fix_all", "repeat_fix")


def versions(step):
    if step not in STEPS:
        raise ValueError(step)
    common = {"break_all": "bad", "fix_all": "fixed", "repeat_fix": "fixed"}.get(step, "good")
    return {n: ("bad" if step in ("break_one", "repeat_failure") else "fixed")
            if n == "click" and step in ("break_one", "repeat_failure", "fix_one")
            else common for n in NAMES}


def fingerprint(root):
    """Frame sorted relative paths, modes and bytes. Require a frozen regular tree."""
    entries = []
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError("Symlink outside input contract")
        if p.is_dir():
            continue
        if not p.is_file():
            raise ValueError("Non-regular input")
        entries.append((p.relative_to(root).as_posix(), p.stat().st_mode,
                        sha256(p.read_bytes()).hexdigest()))
    if not entries:
        raise ValueError("Empty tree")
    return tuple(entries)


class Runner:
    """One cache per method and block. Tasks return (passed, evidence)."""
    def __init__(self, method, identify=fingerprint):
        self.identify = identify
        if method not in METHODS:
            raise ValueError(method)
        self.method = method
        self.cache = {}

    def run(self, tasks):
        start = clock()
        keys = {}
        if self.method != "full":
            keys = {n: self.identify(root) for n, (root, _) in tasks.items()}
        scan = clock() - start
        combined = tuple(keys.items())
        if self.method == "whole" and combined in self.cache:
            results = self.cache[combined]
            costs = {}
        else:
            results, costs = {}, {}
            for name, (_, execute) in tasks.items():
                if self.method == "parts" and name in self.cache and self.cache[name][0] == keys[name]:
                    results[name] = self.cache[name][1]
                    continue
                before = clock()
                results[name] = execute()
                costs[name] = clock() - before
                if self.method == "parts" and results[name][0]:
                    self.cache[name] = keys[name], results[name]
            if self.method == "whole" and all(ok for ok, _ in results.values()):
                self.cache = {combined: results}
        return results, dict(wall=clock() - start, scan=scan, executed=costs)


def historical(name, version, expected):
    data = invoke(name, version)
    failures = expected["failures"] if version == "bad" else []
    if (data["failures"] != failures or len(data["ids"]) != expected["tests"]
            or len(set(data["ids"])) != len(data["ids"])):
        raise ValueError(f"Unexpected verdict for {name}/{version}")
    return not failures, (data["ids"], failures)


def controls(folder):
    """Three functional checks with the same small integer specification."""
    for version, expr in [("good", "x*x"), ("bad", "x+x"), ("fixed", "(x * x)")]:
        for lang, source in {
            "c": '#include <stdio.h>\nint main(void){int x=7; printf("%d\\n", '+expr+');}',
            "rs": 'fn main(){let x=7; println!("{}", '+expr+');}',
            "js": 'const x=7; console.log('+expr+');',
        }.items():
            root = folder / lang / version
            root.mkdir(parents=True)
            (root / ("main." + lang)).write_text(source + "\n")


def control(lang, version, root):
    source = root / ("main." + lang)
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        if lang == "js":
            command = ["node", source]
        else:
            command = [Path(tmp) / "check"]
            subprocess.run([NATIVE[lang], source, "-o", command[0]], check=True, timeout=60)
        value = subprocess.check_output(command, timeout=30).strip()
    if value != (b"14" if version == "bad" else b"49"):
        raise ValueError("Unexpected control output")
    return value == b"49", value.decode()


def workload(folder, step, expected):
    from functools import partial
    tasks = {}
    for name, version in versions(step).items():
        if name in CASES:
            root = WORK / name / version
            execute = partial(historical, name, version, expected[name])
        else:
            root = folder / name / version
            execute = partial(control, name, version, root)
        tasks[name] = root, execute
    return tasks


def measure(folder, snapshots=None):
    expected = json.loads((HERE / "results.json").read_text())["cases"]
    controls(folder)
    methods_used = METHODS if snapshots is None else ("full", "parts")
    rng = random.Random(2027 if snapshots is None else 2028)
    ids, rows = {}, []
    for block in range(5):
        identify = fingerprint if snapshots is None else snapshots()
        runners = {m: Runner(m, identify) for m in methods_used}
        for step in STEPS:
            tasks = workload(folder, step, expected)
            methods = list(methods_used)
            rng.shuffle(methods)
            runs = {m: runners[m].run(tasks) for m in methods}
            full = runs["full"][0]
            for result, _ in runs.values():
                if list(result.items()) != list(full.items()):
                    raise ValueError("Divergent evidence")
            for name in CASES:
                collection = full[name][1][0]
                if ids.setdefault(name, collection) != collection:
                    raise ValueError("Drifting test identities")
            rows.append(dict(block=block, step=step, failed=[n for n in full if not full[n][0]],
                             runs={m: timing for m, (_, timing) in runs.items()}))
            print(block, step, flush=True)
        if snapshots is not None:
            identify.verify()
    return rows


def main(snapshots=None):
    tools = {t: subprocess.check_output([t, "--version"], text=True).splitlines()[0]
             for t in NATIVE.values()}
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        rows = measure(Path(tmp), snapshots)
    data = dict(python=platform.python_version(), system=platform.system(),
                machine=platform.machine(), tools=tools, rows=rows)
    if snapshots is not None:
        data["contract"] = "snapshots"
    path = Path(sys.argv[1])
    with path.open("x") as out:
        json.dump(data, out, indent=2)
        out.write("\n")


if __name__ == "__main__":
    main()
