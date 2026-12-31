"""Reconstruct the prefix rule and audit all three workers per block."""

import gzip
import json
import sys
from collections import Counter
from fractions import Fraction
from statistics import median

from . import frame, stream
from .forward_report import HERE, audit_job, check
from .frame_report import planner
from .frontier import ARMS, CALIBRATED, PANELS, inputs, order
from .groupby import files
from .learn_report import blocks
from .live import compare
from .pool_queue_report import timing_table


def archive(project):
    with gzip.open(HERE / f"frontier_{project}.json.gz", "rt") as f:
        return json.load(f)


def replay_order(panel, features, profile):
    # Independent Fraction implementation using full ideal prefix sums.
    names = panel[1]
    costs = files(profile, dispatch=0)
    vectors = {f: [x + c for x in v] + features[f] for f, (v, c) in costs.items()}
    cols = list(zip(*vectors.values()))
    totals = list(map(sum, cols))
    chosen = []
    for k in range(1, len(names) + 1):
        missing = [
            sum(sorted(col, reverse=True)[:k]) - sum(vectors[f][j] for f in chosen)
            for j, col in enumerate(cols)
        ]
        scores = {}
        for f in names:
            if f not in chosen:
                losses = [
                    Fraction(x - y, t) for x, y, t in zip(missing, vectors[f], totals)
                ]
                scores[f] = (max(losses), sum(losses))
        chosen.append(min(scores, key=scores.get))
    return chosen


def schedules(panel, features, profile):
    queues = {a: order(panel, features, profile, a) for a in ARMS[1:]}
    if queues["frontier"] != replay_order(panel, features, profile):
        raise ValueError("Prefix replay drift")
    return queues


def clocks(item, *, calibrated):
    job = item["job"]
    load = item["load_ns"]
    if type(load) is not int or load < 0 or bool(load) != calibrated:
        raise ValueError("Profile read drift")
    if (
        any(type(item[k]) is not int for k in ("civil_ns", "elapsed_ns"))
        or item["elapsed_ns"] < load + job["wall_ns"]
    ):
        raise ValueError("Timing drift")
    return abs(item["civil_ns"] - item["elapsed_ns"]) > 10**9


def number(project):
    return 193 if project == "optimize" else 187 + PANELS.index(project)


def verify(data, project):
    if project == "optimize":
        from .optimize import validate

        panel, raw, ref, pins = validate(data["source"], data["target"])
    else:
        panel, raw, ref, pins = inputs(project)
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
        raise ValueError("Missing trials")
    features = rows[0]["live"]["job"]["features"]
    profile = frame.rebuild(raw)
    hybrid = planner(profile, ids, "median")
    queues = schedules(panel, features, profile)
    warnings = []
    for i, row in enumerate(blocks(rows, 10000 + number(project), ARMS), 1):
        for arm, item in row.items():
            if clocks(item, calibrated=arm in CALIBRATED):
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
                    ids,
                    queues[arm],
                    False,
                    job["trace"],
                    job["runs"],
                    bundle=None if arm == "live" else 1,
                )
            audit_job(job, ids, expected, inline=True)
    prior = sum(j["wall_ns"] for j in raw["jobs"]) + data["write_ns"]
    known = set(raw["ids"])
    fresh = {i for i, v in enumerate(ids) if v not in known}
    return queues, prior, fresh, ids, warnings


def render(data, project):
    queues, prior, fresh, ids, warnings = verify(data, project)
    print(f"# D{number(project)} · {project} prefix shortfall")
    print(
        f"\nAll 28 jobs matched {len(ids):,} verdicts across {len(queues['live'])} files with {len(fresh):,} new {'ID' if len(fresh) == 1 else 'IDs'}. Prior calibration and writing cost {prior / 1e6:.2f} ms."
    )
    print(
        f"\nClock differences over one second retained in all comparisons — {warnings or 'none'}."
    )
    print(
        "\nInitial assignments in worker order and overlap with frontier. Collection sums workers. Longest is maximum process time. Both are medians in ms."
    )
    print(
        "\n| Arm | First files | Shared | Collection | Longest |\n|:--|:--|--:|--:|--:|"
    )
    signal = set(queues["frontier"][:3])
    marked = {i for i, v in enumerate(ids) if v.split("::", 1)[0] in signal}
    for arm in ARMS:
        runs = [row[arm]["job"]["runs"] for row in data["rows"]]
        longest = median(max(r["process_ns"] for r in group) for group in runs)
        prefix = overlap = collection = "—"
        if arm in queues:
            prefix = ", ".join(f"`{f}`" for f in queues[arm][:3])
            overlap = str(len(signal.intersection(queues[arm][:3])))
            collection = f"{median(sum(sum(r['collect_ns']) for r in group) for group in runs) / 1e6:.2f}"
        print(f"| {arm} | {prefix} | {overlap} | {collection} | {longest / 1e6:.2f} |")
    print(f"\nSignal covers the {len(marked):,} items in frontier’s first three files.")
    times = timing_table(
        data,
        ARMS,
        {arm: prior if arm in CALIBRATED else 0 for arm in ARMS},
        marked,
        fresh,
    )
    passed = True
    for arm in ARMS[:-1]:
        wins, gain, low, high = compare(times[arm][0], times["frontier"][0])
        sw, sg, *_ = compare(times[arm][1], times["frontier"][1])
        print(
            f"| frontier | {arm} | {gain:.2%} ({wins}) | {low:.2%} to {high:.2%} | {sg:.2%} ({sw}) |"
        )
        passed &= wins >= 4 and gain >= (0.05 if arm == "median" else 0.02)
    print(f"\nFrontier criterion {'met' if passed else 'missed'}.")

    if project == "optimize":
        passed = True
        print("\nProspective peak comparisons use the same controls and thresholds.")
        for arm in ("median", "live", "frontier"):
            wins, gain, lo, hi = compare(times[arm][0], times["peak"][0])
            sw, sg, *_ = compare(times[arm][1], times["peak"][1])
            print(
                f"\nPeak versus {arm} saved {gain:.2%} warm ({wins}/7), range {lo:.2%} to {hi:.2%}, and {sg:.2%} from scratch ({sw}/7)."
            )
            passed &= wins >= 4 and gain >= (0.05 if arm == "median" else 0.02)
        print(f"\nPeak criterion {'met' if passed else 'missed'}.")
    print("""
## Exploratory controls and tail diagnosis

Peak warm savings use paired blocks. The last file on the longest
worker is an association. Its rank is one-based in dispatch order.
Earlier files and startup costs may also explain the gap.""")
    for arm in () if project == "optimize" else ("median", "live"):
        wins, gain, lo, hi = compare(times[arm][0], times["peak"][0])
        print(
            f"\nPeak versus {arm} saved {gain:.2%} warm ({wins}/7), range {lo:.2%} to {hi:.2%}."
        )
    print("\n| Arm | Most frequent final file | Blocks | Rank |\n|:--|:--|--:|--:|")
    for arm, q in queues.items():
        ends = Counter()
        for row in data["rows"]:
            job = row[arm]["job"]
            slow = max(range(3), key=lambda w, job=job: job["runs"][w]["process_ns"])
            ends[ids[job["shards"][slow][-1]].split("::", 1)[0]] += 1
        name, count = ends.most_common(1)[0]
        print(f"| {arm} | `{name}` | {count} | {q.index(name) + 1} |")


if __name__ == "__main__":
    name = sys.argv[1]
    with (
        open(sys.argv[2], "rb")
        if len(sys.argv) > 2
        else gzip.open(HERE / f"frontier_{name}.json.gz", "rb")
    ) as f:
        render(json.load(f), name)
