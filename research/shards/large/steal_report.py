"""Rebuild two-ended claims independently of the online cursor."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from . import frame, stream
from .forward_report import HERE, audit_job, check
from .frame_report import bytes_plan, planner
from .learn_report import blocks
from .live import compare
from .pool_queue_report import timing_table
from .steal import ARMS, PANELS, inputs, order


def archive(project):
    with gzip.open(HERE / f"steal_{project}.json.gz", "rt") as f:
        return json.load(f)


def verify(data, project):
    panel, raw, ref, pins = inputs(project, data.get("source"))
    ids = ref["ids"]
    check(data["oracle"], len(ids))
    if (
        data["packages"] != pins
        or data["oracle_ns"] < data["oracle"]["process_ns"]
        or data["write_ns"] <= 0
    ):
        raise ValueError("Reference drift")
    rows = data["rows"]
    if not rows:
        raise ValueError("Missing jobs")
    counts = rows[0]["fixed"]["job"]["counts"]
    sizes = rows[0]["bytes"]["job"]["sizes"]
    features = {f: [v] for f, v in sizes.items()}
    hybrid = planner(frame.rebuild(raw), ids, "median")
    warnings = []
    for block, row in enumerate(blocks(rows, 10183 + PANELS.index(project), ARMS), 1):
        for arm, item in row.items():
            job = item["job"]
            load = item["load_ns"]
            if type(load) is not int or load < 0 or bool(load) != (arm == "median"):
                raise ValueError("Read drift")
            if (
                type(item["civil_ns"]) is not int
                or item["elapsed_ns"] < load + job["wall_ns"]
            ):
                raise ValueError("Timing drift")
            if abs(item["civil_ns"] - item["elapsed_ns"]) > 10**9:
                warnings.append((block, arm))
            if arm == "median":
                expected = hybrid
            elif arm == "bytes":
                if job["sizes"] != sizes:
                    raise ValueError("Byte drift")
                expected = bytes_plan(job, ids, panel)
            else:
                if (
                    job["features"] != features
                    or not 0 < job["route_ns"] < job["publish_ns"]
                ):
                    raise ValueError("Route drift")
                kwargs = {}
                if arm == "live":
                    files = stream.order(panel, features, "stream_bytes")
                else:
                    if job["counts"] != counts:
                        raise ValueError("Signal drift")
                    files, n = order(panel, features, counts, arm)
                    kwargs["bundle" if arm == "fixed" else "tail"] = n
                expected = stream.replay(
                    ids, files, False, job["trace"], job["runs"], **kwargs
                )
            audit_job(job, ids, expected, inline=True)
    prior = sum(j["wall_ns"] for j in raw["jobs"]) + data["write_ns"]
    known = set(raw["ids"])
    fresh = {i for i, v in enumerate(ids) if v not in known}
    marked = {i for i, v in enumerate(ids) if counts[v.split("::", 1)[0]]}
    return prior, fresh, marked, ids, warnings


def render(data, project):
    prior, fresh, marked, ids, warnings = verify(data, project)
    print(f"# D{183 + PANELS.index(project)} · {project} setup stealing")
    print(
        f"\nAll 42 targets matched {len(ids):,} verdicts. Signal covers {len(marked):,} items and new covers {len(fresh):,}. Hybrid calibration and writing cost {prior / 1e6:.2f} ms."
    )
    print(
        f"\nJobs with clock differences over one second, retained in all comparisons: {warnings or 'none'}."
    )
    print("""
Number of workers executing at least one marked case, in block
order. Medians in ms for summed live file collection and longest
worker process. Static arms lack file collection telemetry.

| Arm | Workers | Collection | Longest |
|:--|:--|--:|--:|""")
    for arm in ARMS:
        active = []
        collections = []
        longest = []
        for row in data["rows"]:
            t = row[arm]["job"]
            active.append(
                sum(bool(marked.intersection(shard)) for shard in t["shards"])
            )
            longest.append(max(r["process_ns"] for r in t["runs"]))
            if arm not in ("bytes", "median"):
                collections.append(sum(sum(r["collect_ns"]) for r in t["runs"]))
        amount = f"{median(collections) / 1e6:.2f}" if collections else "—"
        print(
            f"| {arm} | "
            + ", ".join(map(str, active))
            + f" | {amount} | {median(longest) / 1e6:.2f} |"
        )
    times = timing_table(
        data,
        ARMS,
        {arm: prior if arm == "median" else 0 for arm in ARMS},
        marked,
        fresh,
    )
    passed = True
    for arm in ARMS:
        if arm == "steal":
            continue
        wins, gain, low, high = compare(times[arm][0], times["steal"][0])
        sw, sg, *_ = compare(times[arm][1], times["steal"][1])
        print(
            f"| steal | {arm} | {gain:.2%} ({wins}) | {low:.2%} to {high:.2%} | {sg:.2%} ({sw}) |"
        )
        passed &= wins >= 4 and gain >= (0.05 if arm in ("median", "fixed") else 0.02)
    wins, gain, low, high = compare(times["median"][0], times["live"][0])
    print(
        f"\nExploratory live bytes versus hybrid warm savings {gain:.2%}, range {low:.2%} to {high:.2%}, {wins}/7 wins."
    )
    print(f"\nSteal criterion {'met' if passed else 'missed'}.")


if __name__ == "__main__":
    name = sys.argv[1]
    render(
        archive(name)
        if len(sys.argv) == 2
        else json.loads(Path(sys.argv[2]).read_bytes()),
        name,
    )
