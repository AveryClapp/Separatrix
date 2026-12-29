"""D19 segmentation and D20 placement controls."""

import json
import sys
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from separatrix.sharding import balanced_ends

from .replay import HISTORY, WORK, parts, profile, trial
from .transfer import SUITES, prepare


def policies(control):
    if control:
        return {"balanced": "exact", "hybrid": "hybrid", "individual": "hybrid"}
    return {"count": "exact", "balanced": "exact"}


def segment(durations, setup, method):
    ends, tasks = {}, []
    for name, costs in durations.items():
        k = len(costs) if name == "more" and method == "individual" else parts(name)
        cuts = (
            balanced_ends(costs, k)
            if method in ("balanced", "hybrid") and name == "more"
            else [(i * len(costs) + k - 1) // k for i in range(1, k + 1)]
        )
        ends[name] = cuts
        tasks.extend([name, sum(costs[i:j])] for i, j in zip([0] + cuts, cuts))
    return ends, {"tasks": tasks, "setup": setup, "workers": 3}


def measure(control=False):
    prepare()
    cases = json.loads((HISTORY / "results.json").read_text())["cases"]
    rng = Random(2045 if control else 2044)
    rows = []
    with TemporaryDirectory(dir=WORK) as tmp:
        directory = Path(tmp)
        ids, samples, original = profile(directory, cases, SUITES, items=True)
        costs = {
            n: [median(v) for v in zip(*(r["items_us"] for r in runs))]
            for n, runs in samples.items()
        }
        peak, n, i = max(
            (c + original["setup"][name], name, i)
            for name, times in costs.items()
            for i, c in enumerate(times)
        )
        for block in range(7):
            methods = list(policies(control))
            rng.shuffle(methods)
            runs = {}
            for m in methods:
                start = clock()
                ends, spec = segment(costs, original["setup"], m)
                planning = clock() - start
                t = trial(
                    directory,
                    spec,
                    "fixed",
                    policies(control)[m],
                    ids,
                    cases,
                    SUITES,
                    ends,
                )
                for worker in t["workers"]:
                    for r in worker["runs"]:
                        times = r.pop("items_us")
                        if r["name"] == n and any(
                            ends[n][j] > i and (j == 0 or ends[n][j - 1] <= i)
                            for j in r["chunks"]
                        ):
                            r["critical_us"] = times[i]
                runs[m] = dict(
                    t, segment_ns=planning, total_ns=t["wall_ns"] + planning, ends=ends
                )
            rows.append(runs)
            print(block, flush=True)
    return {
        "samples": samples,
        "setup": original["setup"],
        "critical": [n, i, ids[n][i], peak],
        "rows": rows,
    }


if __name__ == "__main__":
    data = measure(control="--control" in sys.argv)
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, separators=(",", ":"))
        out.write("\n")
