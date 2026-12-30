"""D39. Reconstruct assignments and compute calibration amortization."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from .frame import rebuild
from .replica_report import HERE, audit, read, render_table
from .shock import METHODS, PANEL, ROUTERS
from .sklearn_transfer import SOURCE, TARGET


def archive():
    with gzip.open(HERE / "shock.json.gz", "rt") as f:
        return json.load(f)


def outliers(data):
    """Track expensive source items by exact ID across changes of worker."""
    source = rebuild(data["source"])
    target = data["target"]
    times = source["samples"][0]["us"]
    ids = {name: i for i, name in enumerate(target["ids"])}
    print(
        "\nExploratory item diagnostics in ms. First source protocol ≥500 ms, exact matches only. Target columns give median setup, call and teardown combined across blocks.\n"
    )
    print("| Item | Source | " + " | ".join(METHODS) + " |")
    print("|:--|" + "--:|" * (len(METHODS) + 1))
    for name, t in zip(source["ids"], times):
        if t < 500000 or name not in ids:
            continue
        values = []
        for m in METHODS:
            samples = []
            for row in target["rows"]:
                job = row[m]
                for shard, run in zip(job["shards"], job["runs"]):
                    if ids[name] in shard:
                        samples.append(run["us"][shard.index(ids[name])])
            values.append(median(samples))
        print(
            f"| `{name}` | "
            + " | ".join(f"{v / 1000:.1f}" for v in (t, *values))
            + " |"
        )


def render(data):
    audit(data, PANEL, SOURCE, TARGET, 2064, methods=METHODS, routers=ROUTERS)
    render_table(
        data,
        "D39 · scikit-learn feature selection, imputation and composition",
        methods=METHODS,
        first_only=ROUTERS,
    )
    target = data["target"]
    rows = target["rows"]
    first = data["source"]["jobs"][0]["wall_ns"]
    print(
        f"\nSingle and shock each charge {first / 1e6:.2f} ms of calibration from scratch."
    )
    for baseline in ("cyclic", "bytes"):
        print(
            f"\nProjected target runs to repay calibration and loading versus {baseline}, assuming constant median paired savings and reuse of the loaded profile.\n"
        )
        for m in METHODS[2:]:
            gain = median(row[baseline]["wall_ns"] - row[m]["wall_ns"] for row in rows)
            calibration = (
                first
                if m in ROUTERS
                else sum(t["wall_ns"] for t in data["source"]["jobs"])
            )
            cost = calibration + target["load_ns"] + target["rebuild_ns"]
            count = int(cost // gain + 1) if gain > 0 else "never"
            print(f"* {m} — {count} ({gain / 1e6:.2f} ms saved per run)")
    print("\n| File | LPT | Selective | Single | Shock |")
    print("|:--|:--|:--|:--|:--|")
    for f in PANEL[1]:
        workers = " | ".join(
            ", ".join(map(str, rows[0][m]["routes"][f]))
            for m in ("lpt", "selective", "single", "shock")
        )
        print(f"| {f} | {workers} |")
    outliers(data)


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
