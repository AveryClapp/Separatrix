"""Replay job pairs and separate calibration, cache population and repeat costs."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from . import chain, literal, literal_report, live, stream
from .bytecode_study import MODES, design, inputs, profiles
from .dependency_report import first
from .forward_report import HERE, audit_job, check
from .learn_report import blocks


def archive(project, handoff=False):
    prefix = "handoff" if handoff else "bytecode"
    with gzip.open(HERE / f"{prefix}_{project}.json.gz", "rt") as f:
        return json.load(f)


def validate_cache(pair, mode):
    if len(pair) != 2 or mode not in (*MODES, "switch"):
        raise ValueError("Invalid cache pair")
    last = 0
    for item in pair:
        count, size = item["cache"]
        if (
            type(count) is not int
            or type(size) is not int
            or count < last
            or size < 0
            or (mode == "off") != (count == 0)
            or (count == 0) != (size == 0)
        ):
            raise ValueError("Invalid cache footprint")
        last = count
        for i, r in enumerate(item["job"]["runs"]):
            if mode == "switch":
                if r.get("startup_writer") is not (i == 0):
                    raise ValueError("Invalid startup writer")
            elif "startup_writer" in r:
                raise ValueError("Unexpected writer switch")
            if r["writer"] is not (
                mode in ("all", "switch") or (mode == "one" and i == 0)
            ):
                raise ValueError("Invalid writer")


def check_properties(ids, properties, t):
    expected = set(properties)
    if not any(
        n.endswith("::test_round_sanity[round]") for n in properties
    ) or properties != [n for n in ids if n in expected]:
        raise ValueError("Invalid property manifest")
    for indices, run in zip(t["shards"], t["runs"]):
        if run["properties"] != [ids[i] for i in indices if ids[i] in expected]:
            raise ValueError("Property coverage drift")


def verify(result, project, handoff=False):
    _, seed, arms = design(project, handoff)
    panel = live.STUDIES[project][0]
    data, target = inputs(project)
    ref = chain.reference(data)
    ids = ref["ids"]
    oracle = result["oracle"]
    if (
        result["packages"] != target
        or result["oracle_ns"] < oracle["process_ns"]
        or type(result["write_ns"]) is not int
        or result["write_ns"] <= 0
    ):
        raise ValueError("Reference or profile cost drift")
    check(oracle, len(ids))
    feedback = project == "index"
    if feedback:
        known = data["rows"][0]["fixture"]
        failed = set(data["target"]["failures"])
        errors = set(data["target"]["errors"])
        literal_report.events(oracle, ids, failed, errors, 0, result["oracle_ns"])
    elif project == "mixed":
        known = live.archive(project)["rows"][0]["scout"]["job"]
    else:
        known = data["target"]["rows"][0]["scout"]
    features = known["features"]
    hybrid = live.planner(profiles(data, project), ids, "median")
    for i, row in enumerate(blocks(result["rows"], seed, arms)):
        if feedback:
            files = literal.rank(
                stream.order(panel, features, "stream_bytes"), known["matches"]
            )
            shared = False
        else:
            files, shared = live.dispatch(chain.profile(data, panel, i), "robust")
        for arm, pair in row.items():
            policy, mode = arm.split("_")
            validate_cache(pair, mode)
            for item in pair:
                t = item["job"]
                load = item["load_ns"]
                if (
                    type(load) is not int
                    or load < 0
                    or (load == 0) != (feedback and policy == "live")
                ):
                    raise ValueError("Invalid read cost")
                if policy == "median":
                    expected = hybrid
                else:
                    if (
                        t["features"] != features
                        or not 0 < t["route_ns"] < t["publish_ns"]
                    ):
                        raise ValueError("Live feature drift")
                    if feedback and any(
                        t[k] != known[k] for k in ("matches", "fixtures")
                    ):
                        raise ValueError("Fixture drift")
                    expected = stream.replay(
                        ids,
                        files,
                        shared,
                        t["trace"],
                        t["runs"],
                        priority="dateutil" if feedback else None,
                    )
                audit_job(t, ids, expected, inline=True)
                if project == "mixed":
                    check_properties(ids, oracle["properties"], t)
                if feedback:
                    for shard, r in zip(t["shards"], t["runs"]):
                        literal_report.events(
                            r,
                            [ids[j] for j in shard],
                            failed,
                            errors,
                            t["publish_ns"] + r["plan_ns"],
                            t["wall_ns"],
                        )
    return data


def calibration(data, project, write, arm, i):
    source = data["source"]
    if arm.startswith("median"):
        prior = (
            source["calibration_ns"]
            if project == "index"
            else sum(j["wall_ns"] for j in source["jobs"])
        )
        return write + prior
    return 0 if project == "index" else source["telemetry"][i]["record"]["wall_ns"]


def metrics(item):
    job = item["job"]
    load = item["load_ns"]
    t = live.timing({"jobs": [job], "wall_ns": job["wall_ns"]}, load, 0)
    return (*t[:5], load, t[6])


def render(result, project, handoff=False):
    number, _, arms = design(project, handoff)
    data = verify(result, project, handoff)
    print(
        f"# D{number} · {project} bytecode {'writer handoff' if handoff else 'reuse'}"
    )
    print(
        f"\nAll {14 * len(arms)} jobs reproduced {len(data['target']['ids']):,} target verdicts on three workers. Times are medians in ms. Hybrid is median. Live is {'fixture priority' if project == 'index' else 'robust dispatch'}."
    )
    note = (
        "Switch enables all writers at session start."
        if handoff
        else "The off arm never writes."
    )
    print(f"""
Wall includes profile read. Pair sums both jobs. Scratch adds
prior calibration and profile writing once. Files and MiB count
bytecode after each job. {note}

| Arm | First | Second | Pair | Prior | Scratch | Files 1 | Files 2 | MiB 1 | MiB 2 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|""")
    times = {}
    rows = result["rows"]
    for arm in arms:
        pairs = [r[arm] for r in rows]
        prior = [
            calibration(data, project, result["write_ns"], arm, i) for i in range(7)
        ]
        a, b = zip(*[[metrics(t)[-1] for t in pair] for pair in pairs])
        total = [x + y for x, y in zip(a, b)]
        scratch = [x + y for x, y in zip(prior, total)]
        times[arm] = (a, b, total)
        print(
            f"| {arm} | "
            + " | ".join(
                f"{median(c) / 1e6:.2f}" for c in (a, b, total, prior, scratch)
            )
            + " | "
            + " | ".join(
                f"{median(pair[j]['cache'][0] for pair in pairs)}"
                if k == 0
                else f"{median(pair[j]['cache'][1] for pair in pairs) / 2**20:.2f}"
                for k in range(2)
                for j in range(2)
            )
            + " |"
        )
    print("""
Paired median savings for the candidate, with wins out of seven.

| Candidate | Control | First | Second | Pair |
|:--|:--|--:|--:|--:|""")
    contrasts = [(p + "_one", p + "_all") for p in ("median", "live")]
    contrasts += [(p + "_all", p + "_off") for p in ("median", "live")]
    contrasts += [("live_" + m, "median_" + m) for m in MODES]
    if handoff:
        contrasts = [("live_switch", m) for m in arms[1:]] + [
            ("live_all", "median_all")
        ]
    for a, b in contrasts:
        cells = []
        for x, y in zip(times[a], times[b]):
            wins, gain, _, _ = live.compare(y, x)
            cells.append(f"{gain:.2%} ({wins})")
        print(f"| {a} | {b} | " + " | ".join(cells) + " |")
    if project == "index":
        print("""
First failed report of either kind and first failed call in ms.
Both include profile read. Scratch adds prior cost to first job.
All jobs preserved 18 failed calls and two setup errors.

| Arm | Any 1 | Any 2 | Call 1 | Call 2 | Scratch any | Scratch call |
|:--|--:|--:|--:|--:|--:|--:|""")
        detection = {}
        for arm in arms:
            vals = []
            for i, row in enumerate(rows):
                cost = calibration(data, project, result["write_ns"], arm, i)
                v = [
                    fn(t["job"]) + t["load_ns"]
                    for fn in (literal_report.earliest, first)
                    for t in row[arm]
                ]
                vals.append([*v, cost + v[0], cost + v[2]])
            detection[arm] = list(zip(*vals))[2:4]
            print(
                f"| {arm} | "
                + " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*vals))
                + " |"
            )
        print("""
Paired time saved to first failed call. Ranges span all seven blocks.

| Candidate | Control | First | Second |
|:--|:--|--:|--:|""")
        for a, b in contrasts:
            cells = []
            for x, y in zip(detection[a], detection[b]):
                wins, gain, lo, hi = live.compare(y, x)
                cells.append(f"{gain:.2%} [{lo:.2%}, {hi:.2%}] ({wins})")
            print(f"| {a} | {b} | " + " | ".join(cells) + " |")
    if handoff:
        passed = all(
            live.compare(times[m][2], times["live_switch"][2])[1] >= -0.02
            for m in ("live_one", "live_all")
        )
        if project == "index":
            a, b = detection["live_all"], detection["live_switch"]
            wins, gain, _, _ = live.compare(a[0], b[0])
            passed = (
                passed
                and wins >= 4
                and gain >= 0.05
                and live.compare(a[1], b[1])[1] >= -0.02
            )
        print(f"\nPanel criterion {'met' if passed else 'missed'}.")
    print("""
Worker plan and process sum across workers. Phase and residual
use the longest process. Preparation includes publication.

| Arm | Job | Prepare | Plan | Phase | Residual | Process | Read |
|:--|--:|--:|--:|--:|--:|--:|--:|""")
    for arm in arms:
        for j in range(2):
            cols = zip(*(metrics(row[arm][j])[:-1] for row in rows))
            print(
                f"| {arm} | {j + 1} | "
                + " | ".join(f"{median(c) / 1e6:.3f}" for c in cols)
                + " |"
            )


if __name__ == "__main__":
    project = sys.argv[1]
    handoff = sys.argv[-1] == "--handoff"
    args = sys.argv[2:-1] if handoff else sys.argv[2:]
    result = (
        json.loads(Path(args[0]).read_bytes()) if args else archive(project, handoff)
    )
    render(result, project, handoff)
