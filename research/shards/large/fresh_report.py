"""Offline verification of D92 collection, worker order and dispatch."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .combined_report import replay_stream, timing
from .forward_report import audit_job
from .frame import SOURCE, TARGET
from .fresh import METHODS, NUMERICAL_PANEL, PANEL, SCI, SCI_NEW, SEED
from .replica_report import (
    HERE,
    audit_history,
    bytes_plan,
    local_plan,
    lpt,
    planner,
    read,
)


def archive(project="pandas"):
    name = "fresh_scipy.json.gz" if project == "scipy" else "fresh.json.gz"
    with gzip.open(HERE / name, "rt") as f:
        return json.load(f)


def verify(data, project="pandas"):
    if project == "scipy":
        panel, old, new, seed = NUMERICAL_PANEL, SCI, SCI_NEW, 2117
    elif project == "pandas":
        panel, old, new, seed = PANEL, SOURCE, TARGET, SEED
    else:
        raise ValueError("Unknown study")
    source = audit_history(data, panel, old, new)
    target = data["target"]
    rows = target["rows"]
    ids = target["ids"]
    if len(rows) != 7:
        raise ValueError("Invalid block count")
    sizes = rows[0]["bytes"]["sizes"]
    features = {f: [size] for f, size in sizes.items()}
    rng = Random(seed)
    routes = lpt(source)
    for row in rows:
        order = METHODS.copy()
        rng.shuffle(order)
        if list(row) != order:
            raise ValueError("Block drift")
        for method, t in row.items():
            if method in ("median", "cyclic"):
                expected = planner(source, ids, method)
            elif method == "bytes":
                if t["sizes"] != sizes:
                    raise ValueError("Byte size drift")
                expected = bytes_plan(t, ids, panel)
            elif method == "lpt":
                if t["routes"] != routes or not 0 < t["route_ns"] < t["publish_ns"]:
                    raise ValueError("Route drift")
                expected = local_plan(source, ids, "static", routes)
            else:
                expected = replay_stream(ids, panel, method, features, t)
            audit_job(t, ids, expected, inline=True)


def render(data, project="pandas"):
    verify(data, project)
    panel = NUMERICAL_PANEL if project == "scipy" else PANEL
    prior, target = data["source"], data["target"]
    rows = target["rows"]
    load = target["load_ns"] + target["rebuild_ns"]
    cost = sum(job["wall_ns"] for job in prior["jobs"])
    added = len(set(target["ids"]) - set(prior["ids"]))
    removed = len(set(prior["ids"]) - set(target["ids"]))
    skips = sum(any(p[1] == "skipped" for p in phases) for phases in target["outcomes"])
    print(
        "# D93 · SciPy integration and interpolation"
        if project == "scipy"
        else "# D92 · fresh pandas index transfer"
    )
    print(
        f"\n{len(panel[1])} files, {len(target['ids'])} target cases including {skips} skips or expected failures. {added} added IDs and {removed} removed. All {len(rows) * len(METHODS)} jobs preserved target verdicts."
    )
    print(
        f"\nThree prior jobs cost {cost / 1e6:.2f} ms. Loading and reconstruction took {load / 1e6:.2f} ms. Source and target serial controls took {prior['oracle_ns'] / 1e6:.2f} and {target['oracle_ns'] / 1e6:.2f} ms."
    )
    print(
        "\nMedians in ms. Plan and process sum workers. Phases and residual use the longest worker. Spread is the difference between maximum and minimum process times.\n"
    )
    print(
        "| Method | Prepare | Plan | Phases | Residual | Process | Warm | First use | Scratch | Spread |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    for method in METHODS:
        values = []
        profile = method in ("median", "lpt")
        for row in rows:
            t = row[method]
            times = [r["process_ns"] for r in t["runs"]]
            stats = timing(
                {"jobs": [t], "wall_ns": t["wall_ns"]},
                load if profile else 0,
                cost if profile else 0,
            )
            values.append((*stats, max(times) - min(times)))
        print(
            f"| {method} | "
            + " | ".join(f"{median(v) / 1e6:.2f}" for v in zip(*values))
            + " |"
        )
    print("\nPaired warm ratios and wins for scout.\n")
    for method in METHODS[:-1]:
        ratios = [r[method]["wall_ns"] / r["scout"]["wall_ns"] for r in rows]
        print(
            f"* {method} / scout {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )
    print("\nCollection on longest worker, included in residual.\n")
    for method in METHODS[4:]:
        runs = [max(row[method]["runs"], key=lambda r: r["process_ns"]) for row in rows]
        print(f"* {method} {median(sum(r['collect_ns']) for r in runs) / 1e6:.2f} ms.")
    print(
        f"\nInitial counts were {rows[0]['scout']['runs'][0]['counts']} across a manifest of {sum(rows[0]['bytes']['sizes'].values())} bytes."
    )


if __name__ == "__main__":
    args = sys.argv[1:]
    project = args.pop(0) if args and args[0] == "scipy" else "pandas"
    render(read(Path(args[0])) if args else archive(project), project)
