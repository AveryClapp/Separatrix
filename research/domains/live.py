"""Replay the D6 workload with the actual compartment optimizer in the timed path."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import median
import sys
from time import perf_counter_ns as clock

from separatrix.accelerate import Batch
from separatrix.compartments import plan
from .run import HERE, NAMES, task

METHODS = ("single", "independent", "joint")


def live():
    rng = Random(2030)
    output = {}
    traces = json.loads((HERE / "traces.json").read_text())
    for name, rows in json.loads((HERE / "results.json").read_text())["data"].items():
        train = traces[name]["masks"][:100]
        times = [median(r["runs"]["full"]["executed"][k] for r in rows
                        if r["index"] == -1)/1e6 for k in NAMES]
        out = output[name] = []
        for r in rows:
            if r["index"] == -1:
                versions = [0]*len(NAMES)
                workers = {}
            versions = [v+((r["mask"] >> i) & 1) for i, v in enumerate(versions)]
            tasks = [task(k, v) for k, v in zip(NAMES, versions)]
            methods = list(METHODS)
            rng.shuffle(methods)
            timings = {}
            for method in methods:
                start = clock()
                if method not in workers:
                    ends = (tuple(range(1, len(tasks)+1)) if method == "single"
                            else plan(train, times, 1, independent=method == "independent").ends)
                    workers[method] = Batch(ends)
                result, executed = workers[method].run(tasks)
                elapsed = clock()-start
                if len(result) != len(tasks) or any(
                        code or stderr or sha256(stdout).hexdigest() != r["digests"][k]
                        for k, (code, stdout, stderr) in zip(NAMES, result)):
                    raise ValueError("Unexpected output")
                timings[method] = dict(ns=elapsed, launched=executed, ends=workers[method].ends)
            out.append(timings)
        print(name, flush=True)
    return output


if __name__ == "__main__":
    data = live()
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, separators=(",", ":"))
        out.write("\n")
