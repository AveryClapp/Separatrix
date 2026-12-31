"""Replay D194–195 width choices, traces and all worker ledgers."""

import gzip
import json
import sys
from statistics import median

from . import frame, stream
from .forward_report import HERE, audit_job, check
from .frame_report import planner
from .frontier import order
from .frontier_report import clocks
from .learn_report import blocks
from .live import compare
from .peak_width import ARMS, PANELS, bounds, dataset, dispatch
from .pool_queue_report import timing_table


def archive(project):
    with gzip.open(HERE / f"peak_width_{project}.json.gz", "rt") as f:
        return json.load(f)


def verify(data, project):
    panel, raw, ref, pins = dataset(project)
    ids = ref["ids"]
    check(data["oracle"], len(ids))
    if (
        data["packages"] != pins
        or data["oracle_ns"] < data["oracle"]["process_ns"]
        or data["write_ns"] <= 0
    ):
        raise ValueError("Reference drift")
    profile = frame.rebuild(raw)
    hybrid = planner(profile, ids, "median")
    rows = data["rows"]
    if not rows:
        raise ValueError("Missing jobs")
    features = rows[0]["whole"]["job"]["features"]
    ranked = order(panel, features, profile, "peak")
    scores = bounds(profile, ranked[0])
    widths = {"whole": False, "three": 3, "adaptive": min(scores, key=scores.get)}
    for arm, width in widths.items():
        if dispatch(panel, profile, arm) != (ranked, width):
            raise ValueError("Width drift")
    warnings = []
    for i, row in enumerate(blocks(rows, 10194 + PANELS.index(project), ARMS), 1):
        for arm, item in row.items():
            if clocks(item, calibrated=True):
                warnings.append((i, arm))
            job = item["job"]
            if arm == "median":
                expected = hybrid
            else:
                if (
                    job["features"] != features
                    or not 0 < job["route_ns"] < job["publish_ns"]
                ):
                    raise ValueError("Route drift")
                expected = stream.replay(
                    ids, ranked, widths[arm], job["trace"], job["runs"]
                )
            audit_job(job, ids, expected, inline=True)
    prior = sum(j["wall_ns"] for j in raw["jobs"]) + data["write_ns"]
    known = set(raw["ids"])
    fresh = {i for i, v in enumerate(ids) if v not in known}
    marked = {i for i, v in enumerate(ids) if v.split("::", 1)[0] == ranked[0]}
    return scores, prior, fresh, marked, ids, warnings, ranked[0]


def render(data, project):
    scores, prior, fresh, marked, ids, warnings, leader = verify(data, project)
    print(f"# D{194 + PANELS.index(project)} · uncertainty-aware width on {project}")
    print(
        f"\nAll 28 jobs matched {len(ids):,} verdicts including {len(fresh):,} new {'ID' if len(fresh) == 1 else 'IDs'}. Calibration and writing cost {prior / 1e6:.2f} ms."
    )
    print(
        f"\nClock differences over one second retained in all comparisons — {warnings or 'none'}."
    )
    print(
        f"\nSignal covers {len(marked):,} items in `{leader}`. Chosen width {min(scores, key=scores.get)}."
    )
    print("\n| Width | Worst normalized bound |\n|--:|--:|")
    for w, x in scores.items():
        print(f"| {w} | {float(x):.4f} |")
    print(
        "\nMedian summed collection and longest worker in ms. Static hybrid lacks collection telemetry.\n\n| Arm | Collection | Longest |\n|:--|--:|--:|"
    )
    for arm in ARMS:
        runs = [row[arm]["job"]["runs"] for row in data["rows"]]
        longest = median(max(r["process_ns"] for r in group) for group in runs)
        collection = (
            "—"
            if arm == "median"
            else f"{median(sum(sum(r['collect_ns']) for r in group) for group in runs) / 1e6:.2f}"
        )
        print(f"| {arm} | {collection} | {longest / 1e6:.2f} |")
    times = timing_table(data, ARMS, dict.fromkeys(ARMS, prior), marked, fresh)
    passed = True
    for arm in ARMS[:-1]:
        wins, gain, low, high = compare(times[arm][0], times["adaptive"][0])
        sw, sg, *_ = compare(times[arm][1], times["adaptive"][1])
        print(
            f"| adaptive | {arm} | {gain:.2%} ({wins}) | {low:.2%} to {high:.2%} | {sg:.2%} ({sw}) |"
        )
        passed &= wins >= 4 and gain >= (0.02 if arm == "three" else 0.05)
    print(f"\nAdaptive criterion {'met' if passed else 'missed'}.")


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "pooled"
    if len(sys.argv) <= 2:
        render(archive(name), name)
    else:
        with open(sys.argv[2], "rb") as f:
            render(json.load(f), name)
