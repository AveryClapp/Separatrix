"""D14. Keep Ninja as the executor and vary only independent declarations."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from separatrix.scheduling import largest_sources_first
from . import holdout
from .order import build
from .run import HERE, PROJECTS, WORK, prepare, sources

NAMES = (*PROJECTS, *holdout.PROJECTS)
METHODS = ("lexical", "shuffle", "size")


def reorder(root, method, rng):
    """For our generated flat templates only. No general Ninja text parsing."""
    graph = root/"build.ninja"
    lines = graph.read_text().splitlines()
    before = lines.index(next(line for line in lines if line.startswith("build ")))
    commands = {s.split()[-1]: s for s in lines[before:-1]}
    if len(commands) != len(lines)-before-1 or not lines[-1].startswith("build program: link "):
        raise ValueError("Unexpected graph structure")
    paths = sorted(commands)
    if method == "shuffle":
        rng.shuffle(paths)
    elif method == "size":
        paths = largest_sources_first(paths, root)
    elif method != "lexical":
        raise ValueError(method)
    lines[before:-1] = [commands[p] for p in paths]
    graph.write_text("\n".join(lines)+"\n")
    return paths


def references():
    refs = {r["project"]: [r["binary"],r["stdout"]] for r in
            json.loads((HERE/"results.json").read_text())["rows"] if r["step"]=="cold"}
    refs.update({r["project"]:r["digests"] for r in json.loads(
        (HERE/"holdout-results.json").read_text())})
    return refs


def measure():
    WORK.mkdir(parents=True, exist_ok=True)
    refs = references()
    rng, shuffle = Random(2037), Random(2038)
    rows = []
    for name in NAMES:
        if name in PROJECTS:
            inputs = sources(name)
        else:
            spec = holdout.snapshot(name, "target")
            inputs = spec[0]
        sizes = {p:len(b) for p,b in inputs.items() if p.endswith(".c")}
        for block in range(7):
            methods = list(METHODS)
            rng.shuffle(methods)
            runs = {}
            for method in methods:
                with TemporaryDirectory(dir=WORK) as tmp:
                    root = Path(tmp)
                    if name in PROJECTS:
                        prepare(root, inputs, "", "cold", "ninja")
                        options = {}
                    else:
                        options = holdout.configure(root, spec)
                    start = clock()
                    order = reorder(root, method, shuffle)
                    cost = clock()-start
                    t, output = build(root, name, "ninja", None, **options)
                    digests = list(output) if not options else [sha256(b).hexdigest() for b in output]
                    if digests != refs[name]:
                        raise ValueError(f"{name}/{method} drift")
                    log = (root/".ninja_log").read_bytes()
                    start = clock()
                    subprocess.run(["ninja", "-j4", "program"], cwd=root, capture_output=True,
                                   check=True, timeout=90)
                    noop = clock()-start
                    if (log != (root/".ninja_log").read_bytes() or
                            sha256((root/"program").read_bytes()).hexdigest() != digests[0]):
                        raise ValueError("Unstable incremental state")
                    runs[method] = dict(t, plan=cost, total=t["wall"]+cost, noop=noop, order=order)
            rows.append(dict(project=name, block=block, sizes=sizes, digests=refs[name], runs=runs))
            print(name, block, flush=True)
    return rows


if __name__ == "__main__":
    rows = measure()
    with Path(sys.argv[1]).open("x") as out:
        json.dump(rows, out, indent=2)
        out.write("\n")
