"""D70. Paired end-to-end planner timings with exact route comparison."""

import json
import sys
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter_ns as clock

from .combined import STUDIES, histories
from .crossing import exhaustive_step_search, improve
from .residual import route

HERE = Path(__file__).parent
SEARCH = {"original": exhaustive_step_search, "delta": improve}


def panels():
    for project in STUDIES:
        sources = histories(project)[1]
        yield from zip((*STUDIES[project][-1], project), sources)


def blocks():
    rng = Random(2095)
    for name, source in panels():
        order = []
        for _ in range(11):
            methods = list(SEARCH)
            rng.shuffle(methods)
            order.append(methods)
        yield name, source, order


def measure():
    data = {}
    for name, source, order in blocks():
        expected = route(source, "refine", search=exhaustive_step_search)
        if route(source, "refine") != expected:
            raise ValueError("Validation drift")
        rows = []
        for methods in order:
            row = {}
            for method in methods:
                search = SEARCH[method]
                start = clock()
                actual = route(source, "refine", search=search)
                elapsed = clock() - start
                if actual != expected:
                    raise ValueError("Timed route drift")
                row[method] = elapsed
            rows.append(row)
        data[name] = {"routes": expected, "rows": rows}
    return data


def render(data):
    print("# D70 · full refine planning time")
    print(
        "\nMedians in ms. Paired ratios divide original by delta. Both methods operate on identical loaded inputs.\n"
    )
    print("| Panel | Files | Items | Original | Delta | Ratio | Range | Wins |")
    print("|:--|--:|--:|--:|--:|--:|:--|--:|")
    if len(data) != 6:
        raise ValueError("Panel count drift")
    for name, source, order in blocks():
        routes = data[name]["routes"]
        if any(route(source, "refine", search=s) != routes for s in SEARCH.values()):
            raise ValueError("Route drift")
        rows = data[name]["rows"]
        if len(rows) != len(order) or any(
            list(row) != methods
            or any(type(x) is not int or x <= 0 for x in row.values())
            for row, methods in zip(rows, order)
        ):
            raise ValueError("Timing block drift")
        old, new = [median(row[m] for row in rows) / 1e6 for m in SEARCH]
        ratios = [r["original"] / r["delta"] for r in rows]
        print(
            f"| {name} | {len(routes)} | {len(source['ids'])} | {old:.3f} | {new:.3f} | {median(ratios):.3f}× | {min(ratios):.3f}–{max(ratios):.3f} | {sum(x > 1 for x in ratios)}/11 |"
        )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with Path(sys.argv[1]).open("x") as out:
            data = measure()
            json.dump(data, out, indent=2)
            out.write("\n")
    else:
        data = json.loads((HERE / "delta.json").read_text())
    render(data)
