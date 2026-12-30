"""D95. Local serialization of fixed three-worker routes for D89–93."""

import json
import sys
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from .frame_report import HERE
from .id_cost import threshold
from .reuse_cost import panels


def read(path, names):
    routes = json.loads(path.read_bytes())
    if (
        set(routes) != names
        or any(
            not isinstance(owners, list)
            or not owners
            or any(type(w) is not int or w not in range(3) for w in owners)
            or owners != sorted(set(owners))
            for owners in routes.values()
        )
        or {w for owners in routes.values() for w in owners} != set(range(3))
    ):
        raise ValueError("Invalid three-worker route")
    return routes


def measure(path, routes):
    names = set(routes)
    times = []
    for _ in range(21):
        start = clock()
        path.write_text(json.dumps(routes, separators=(",", ":")))
        saved = clock()
        loaded = read(path, names)
        end = clock()
        if loaded != routes:
            raise ValueError("Route round trip failed")
        times.append([saved - start, end - saved])
    return times


def report(output=None):
    if output is None:
        data = json.loads((HERE / "route_cost.json").read_text())
    else:
        data = {}
    print("# D95 · loading precomputed three-worker routes")
    print(
        "\nExploratory local microbenchmark with 21 write/read pairs per panel. All seven audited jobs per panel used the same profile-based route. Every timed read validated the file set and worker lists. Exact equality with the original route was checked outside timing.\n"
    )
    print(
        "| Panel | Bytes | Write (µs) | Read (µs) | Original plan (µs) | Modeled break-even jobs |"
    )
    print("|:--|--:|--:|--:|--:|--:|")
    for panel, load, calibration, rows, method in panels():
        jobs = [
            r[method]["jobs"][0] if "jobs" in r[method] else r[method] for r in rows
        ]
        routes = jobs[0]["routes"]
        if any(j["routes"] != routes for j in jobs):
            raise ValueError("Route drift")
        key = str(panel)
        if output is not None:
            with TemporaryDirectory() as temp:
                data[key] = measure(Path(temp) / "route.json", routes)
        times = data[key]
        if len(times) != 21 or any(
            len(pair) != 2 or any(type(t) is not int or t <= 0 for t in pair)
            for pair in times
        ):
            raise ValueError("Invalid cache timings")
        write, read_ns = map(median, zip(*times))
        plan = median(j["route_ns"] for j in jobs)
        gain = median(
            r["scout"]["wall_ns"] - r[method]["wall_ns"] + j["route_ns"] - read_ns
            for r, j in zip(rows, jobs)
        )
        uses = threshold(calibration + load + plan + write, gain)
        size = len(json.dumps(routes, separators=(",", ":")).encode())
        print(
            f"| D{panel} | {size} | {write / 1e3:.2f} | {read_ns / 1e3:.2f} | {plan / 1e3:.2f} | {uses or 'never'} |"
        )
    print(
        "\nThe model pays calibration, one history load, one median plan and one write. It replaces only route planning in each measured job with the median read, keeping every test, collection and verdict check. Break-even uses the median paired saving against scout. The job timings with cached routes are projections."
    )
    print(
        "\nAssumes identical ordered manifests, worker count, profiles and planner settings. The file-set check alone cannot establish freshness. This experiment used a trusted local temporary file, warm filesystem caches and no remote transfer or durability guarantee. It does not enable caching in CI."
    )
    if output is not None:
        with output.open("x") as f:
            json.dump(data, f, indent=2)
            f.write("\n")


if __name__ == "__main__":
    report(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
