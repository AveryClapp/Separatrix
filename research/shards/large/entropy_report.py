"""D43. Rebuild cold assignments and compare proxy shares with timed work."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from .entropy import COLD, METHODS, PANEL, placement, route
from .frame import SOURCE, TARGET
from .replica_report import HERE, audit, read, render_table


def archive():
    with gzip.open(HERE / "entropy.json.gz", "rt") as f:
        return json.load(f)


def verify(data, *, panel=PANEL, old=SOURCE, new=TARGET, seed=2068, methods=METHODS):
    rows = data["target"]["rows"]
    if len(rows) != 7:
        raise ValueError("Missing blocks")
    values = rows[0]["minimax"]["features"]
    compressed = {f: v[:2] for f, v in values.items()}
    if {f: v[0] for f, v in values.items()} != rows[0]["bytes"]["sizes"]:
        raise ValueError("File size drift")
    static = {}
    for m in COLD:
        observed = compressed if m == "compressed" else values
        static[m] = route(observed, m, panel)
        if any(row[m]["features"] != observed for row in rows):
            raise ValueError("Feature drift")
    audit(
        data,
        panel,
        old,
        new,
        seed,
        methods=methods,
        routers={"robust": placement},
        static=static,
    )
    return values


def largest_share(weights, routes):
    totals = [0, 0, 0]
    for f, value in weights.items():
        (worker,) = routes[f]
        totals[worker] += value
    return max(totals) / sum(totals)


def hotspots(target, values):
    """Use only completed byte-control jobs for post hoc cost attribution."""
    files = [name.split("::", 1)[0] for name in target["ids"]]
    shares = {f: [] for f in values}
    for row in target["rows"]:
        job = row["bytes"]
        times = dict.fromkeys(values, 0)
        for shard, run in zip(job["shards"], job["runs"]):
            for i, t in zip(shard, run["us"]):
                times[files[i]] += t
        total = sum(times.values())
        for f, t in times.items():
            shares[f].append(t / total)
    print(
        "\nFive largest median file shares of measured phase time under byte placement. These observations never enter routing.\n"
    )
    print("| File | Bytes | Compressed | Markers | Phase time |")
    print("|:--|--:|--:|--:|--:|")
    totals = list(map(sum, zip(*values.values())))
    for f in sorted(shares, key=lambda f: -median(shares[f]))[:5]:
        fractions = [v / n for v, n in zip(values[f], totals)]
        fractions.append(median(shares[f]))
        print(f"| {f} | " + " | ".join(f"{v:.2%}" for v in fractions) + " |")


def render(data):
    values = verify(data)
    render_table(
        data, "D43R · pandas indexing and reshaping", methods=METHODS, unprofiled=COLD
    )
    diagnostics(data, values)
    blend_ratios(data["target"]["rows"])


def diagnostics(data, values):
    rows = data["target"]["rows"]
    print(
        "\nExploratory largest worker shares. The phase column gives median maximum share of setup, call and teardown time combined. The last column includes process overhead.\n"
    )
    print("| Method | Bytes | Compressed | Markers | Phase time | Process time |")
    print("|:--|--:|--:|--:|--:|--:|")
    for m in ("bytes", *COLD, "lpt", "robust"):
        shares = [
            largest_share({f: v[i] for f, v in values.items()}, rows[0][m]["routes"])
            for i in range(3)
        ]
        for key in ("us", "process_ns"):
            fractions = []
            for row in rows:
                times = [
                    sum(run[key]) if key == "us" else run[key] for run in row[m]["runs"]
                ]
                fractions.append(max(times) / sum(times))
            shares.append(median(fractions))
        print(f"| {m} | " + " | ".join(f"{v:.2%}" for v in shares) + " |")

    hotspots(data["target"], values)


def blend_ratios(rows):
    print("\nExploratory paired warm ratios for blend.\n")
    for m in ("bytes", "compressed", "median", "robust"):
        ratios = [row[m]["wall_ns"] / row["blend"]["wall_ns"] for row in rows]
        print(
            f"* {m} / blend {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/{len(rows)} wins."
        )


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
