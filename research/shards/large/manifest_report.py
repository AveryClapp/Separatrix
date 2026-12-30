"""Verify transferred counts, scheduling decisions and timed queue ownership."""

import gzip
import json
import sys
from functools import partial
from pathlib import Path
from statistics import median

from .anchor_report import worker_spreads
from .frame import SOURCE, TARGET
from .manifest import COUNTS, METHODS, PANELS, frequencies, route
from .replica_report import HERE, audit, read, render_table
from .reserve import reconstruct
from .slack import route as proxy
from .slack_report import cold_replay


def archive(project):
    with gzip.open(HERE / f"manifest_{project}.json.gz", "rt") as stream:
        return json.load(stream)


def load(folder):
    return {
        **read(folder),
        "collection": json.loads((folder / "collection.json").read_text()),
    }


def verify(data, project):
    panel, seed = PANELS[project]
    collection = data["collection"]
    if (
        collection["ids"] != data["source"]["ids"]
        or not 0 < collection["collect_ns"] < collection["wall_ns"]
    ):
        raise ValueError("Collection drift")
    counts = frequencies(collection["ids"])
    rows = data["target"]["rows"]
    if len(rows) != 7:
        raise ValueError("Missing blocks")
    sizes = rows[0]["bytes"]["sizes"]
    static = {}
    dynamic = {"reserve_one": partial(reconstruct, method="reserve_one")}
    for m in COUNTS:
        if any(r[m]["counts"] != counts or r[m]["sizes"] != sizes for r in rows):
            raise ValueError("Transferred count or size drift")
        static[m] = route(counts, sizes, m, panel)
    values = rows[0]["budget"]["features"]
    if {f: v[0] for f, v in values.items()} != sizes:
        raise ValueError("Feature size drift")
    for m in ("slack", "budget"):
        expected = values if m == "budget" else {f: v[:3] for f, v in values.items()}
        if any(r[m]["features"] != expected for r in rows):
            raise ValueError("Feature drift")
        static[m] = proxy(expected, m, panel)
    for m, routes in static.items():
        if any(len(w) > 1 for w in routes.values()):
            dynamic[m] = partial(cold_replay, routes=routes)
        elif any("trace" in row[m] for row in rows):
            raise ValueError("Unexpected claims")
    audit(
        data,
        panel,
        SOURCE,
        TARGET,
        seed,
        methods=METHODS,
        static=static,
        dynamic=dynamic,
    )


def protocol_breakdown(source):
    print(
        "\nPrior elapsed times summed across workers in ms. Medians over three jobs. Outside phases is protocol minus setup, call and teardown.\n"
    )
    print("| Prior outcome | Items | Phases | Protocol | Outside phases |")
    print("|:--|--:|--:|--:|--:|")
    skips = {
        i
        for i, phases in enumerate(source["outcomes"])
        if any(p[1] == "skipped" for p in phases)
    }
    for label, indices in [
        ("Skip or expected failure", skips),
        ("Other", set(range(len(source["ids"]))) - skips),
    ]:
        totals = []
        for job in source["jobs"]:
            phases = protocol = 0
            for shard, run in zip(job["shards"], job["runs"]):
                for i, t, u in zip(shard, run["protocol_us"], run["us"]):
                    if i in indices:
                        protocol += t
                        phases += u
            totals.append((phases, protocol, protocol - phases))
        times = " | ".join(f"{median(v) / 1000:.2f}" for v in zip(*totals))
        print(f"| {label} | {len(indices)} | {times} |")


def render(data, project):
    verify(data, project)
    title = {
        "extension": "D61 · pandas extension arrays",
        "containers": "D62 · pandas frames and series",
    }[project]
    collection = data["collection"]
    render_table(
        data,
        title,
        methods=METHODS,
        unprofiled=("slack", "budget", *COUNTS),
        first_only=("reserve_one",),
        acquisition={m: collection["wall_ns"] for m in COUNTS},
    )
    rows = data["target"]["rows"]
    old = frequencies(collection["ids"])
    new = frequencies(data["target"]["ids"])
    print(
        f"\nCollection took {collection['collect_ns'] / 1e6:.2f} ms, {collection['wall_ns'] / 1e6:.2f} ms with counting and publication. Count, mixed, largest and hedge pay this from scratch and read the manifest on every job. {sum(old[f] != new[f] for f in new)} of {len(new)} file counts changed."
    )
    protocol_breakdown(data["source"])
    worker_spreads(rows, METHODS)
    print("\nShared items and summed median worker claim time per job.\n")
    print("| Method | Shared files | Prior | Target | Claims (ms) |")
    print("|:--|:--|--:|--:|--:|")
    for m in ("reserve_one", "slack", "budget", "largest", "hedge"):
        shared = [f for f, w in rows[0][m]["routes"].items() if len(w) > 1]
        claims = (
            median(sum(r["dispatch_ns"] for r in row[m]["runs"]) for row in rows)
            if shared
            else 0
        )
        print(
            f"| {m} | {', '.join(shared) or 'none'} | {sum(old[f] for f in shared)} | {sum(new[f] for f in shared)} | {claims / 1e6:.2f} |"
        )


if __name__ == "__main__":
    project = sys.argv[1]
    render(load(Path(sys.argv[2])) if len(sys.argv) > 2 else archive(project), project)
