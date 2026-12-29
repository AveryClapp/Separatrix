"""Measure cold builds under profiled list scheduling, with a plain Ninja reference."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from separatrix.scheduling import longest_first, profiles
from .run import HERE, PROJECTS, WORK, LUA, prepare, sources

METHODS = ("ninja", "lexical", "longest")


def train(name, rows):
    samples = [r["runs"]["ninja"]["actions_ms"] for r in rows
               if r["project"] == name and r["step"] == "cold"]
    if len(samples) != 5:
        raise ValueError("Missing calibration data")
    return {p: median(t[p] for t in samples) for p in samples[0] if p.endswith(".o")}


def build(root, name, method, weights, *, flags=(), libs=(), args=None, oracle=None):
    def invoke(args):
        result = subprocess.run(args, capture_output=True, cwd=root, timeout=90)
        if result.returncode:
            raise RuntimeError((result.stdout[-1600:], result.stderr[-800:]))
        return result

    def compile_one(obj):
        before = clock()
        invoke(["clang", "-O2", "-DHAVE_UNISTD_H", "-I.", *flags, "-MMD", "-MF", obj+".d",
                "-c", obj[:-2]+".c", "-o", obj])
        return obj, [before-start, clock()-before]

    start = clock()
    if method in ("ninja", "informed"):
        invoke(["ninja", "-j4", "program"])
    else:
        objects = sorted(p.stem+".o" for p in root.glob("*.c"))
        if method == "longest" and weights is None:
            history = profiles((root/".ninja_log").read_text().splitlines())
            weights = {k:v for k,v in history.items() if k.endswith(".o")}
        if method == "size":
            weights = {obj: (root/(obj[:-2]+".c")).stat().st_size for obj in objects}
        order = longest_first(objects, weights) if method in ("longest", "size") else objects
        with ThreadPoolExecutor(max_workers=4) as pool:
            actions = dict(pool.map(compile_one, order))
        link = clock()
        invoke(["clang", *objects, *libs, "-o", "program"])
        actions["program"] = [link-start, clock()-link]
    binary = (root/"program").read_bytes()
    built = clock()
    if args is None:
        args = ["-e", LUA] if name == "lua" else []
    result = invoke(["./program", *args])
    end = clock()
    if oracle is None and result.stderr:
        raise ValueError("Unexpected stderr")
    if method in ("ninja", "informed"):
        actions = {}
        count = len(list(root.glob("*.c")))+1
        for line in (root/".ninja_log").read_text().splitlines()[-count:]:
            a, b, _, target, *_ = line.split("\t")
            actions[target] = [int(a)*10**6, (int(b)-int(a))*10**6]
    timing = dict(wall=end-start, build=built-start, test=end-built, actions=actions)
    if oracle is not None:
        return timing, (binary, result.stdout, result.stderr, oracle(root, result))
    return timing, (sha256(binary).hexdigest(), sha256(result.stdout).hexdigest())


def measure():
    old = json.loads((HERE/"results.json").read_text())["rows"]
    rng = Random(2034)
    rows = []
    for name, spec in PROJECTS.items():
        inputs = sources(name)
        weights = train(name, old)
        expected = next((r["binary"],r["stdout"]) for r in old
                        if r["project"]==name and r["step"]=="cold")
        for block in range(7):
            methods = list(METHODS)
            rng.shuffle(methods)
            runs = {}
            for method in methods:
                with TemporaryDirectory(dir=WORK) as tmp:
                    root = Path(tmp)
                    prepare(root, inputs, Path(spec[3]).name, "cold", "ninja")
                    runs[method], evidence = build(root, name, method, weights)
                    if evidence != expected:
                        raise ValueError(f"Output mismatch for {name}/{method}")
            rows.append(dict(project=name, block=block, digests=expected, runs=runs))
            print(name, block, flush=True)
    return rows


if __name__ == "__main__":
    data = measure()
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, indent=2)
        out.write("\n")
