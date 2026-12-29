"""Reconstruct each group's misses and report the paired block totals."""
import json
from random import Random
from statistics import median
from .live import HERE, METHODS, NAMES


def summarize():
    rng = Random(2030)
    d6 = json.loads((HERE / "results.json").read_text())["data"]
    live = json.loads((HERE / "live.json").read_text())
    if list(live) != list(d6):
        raise ValueError("Incomplete live panel")
    for name, rows in live.items():
        if len(rows) != len(d6[name]):
            raise ValueError("Missing live transition")
        for row, original in zip(rows, d6[name]):
            methods = list(METHODS)
            rng.shuffle(methods)
            if list(row) != methods:
                raise ValueError("Unexpected method order")
            for method, record in row.items():
                ends = record["ends"]
                if (ends != rows[0][method]["ends"] or ends[-1] != len(NAMES)
                        or sorted(set(ends)) != ends or ends[0] < 1):
                    raise ValueError("Invalid layout")
                launched = []
                for i, j in zip([0]+ends, ends):
                    if original["index"] == -1 or original["mask"] & ((1 << j) - (1 << i)):
                        launched.extend(range(i, j))
                if record["launched"] != launched or record["ns"] <= 0:
                    raise ValueError("Unexpected cache outcome")
        sums = {m: [sum(r[m]["ns"] for r in rows[i:i+14])/1e6 for i in range(0, 42, 14)]
                for m in METHODS}
        yield name, sums


if __name__ == "__main__":
    print("| Trace | Block totals in ms (single / independent / joint) | Independent / single | Joint / single |")
    print("|:--|:--|--:|--:|")
    for trace, sums in summarize():
        times = [" / ".join(f"{t:.1f}" for t in block) for block in zip(*sums.values())]
        ratios = [median(x/y for x, y in zip(sums[m], sums["single"])) for m in METHODS[1:]]
        print(f"| {trace} | {' · '.join(times)} | {ratios[0]:.3f} | {ratios[1]:.3f} |")
