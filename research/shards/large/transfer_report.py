"""Reconstruct cache admission, source profiles and target plans offline."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from . import bytecode_study as study
from . import import_cache, learn, literal, literal_report, live, stream
from .bytecode_report import check_properties, metrics
from .combined_report import replay_stream
from .dependency_report import first
from .forward_report import HERE, audit_job, check
from .learn_report import blocks
from .transfer_cache import ARMS, ENVS, OLD


def archive(project):
    with gzip.open(HERE / f"transfer_cache_{project}.json.gz", "rt") as f:
        return json.load(f)


def volume(entries, names):
    return sum(entries[n][0] for n in names)


def audit_cache(entries, row):
    if not entries or list(entries) != sorted(entries):
        raise ValueError("Invalid manifest")
    for name, values in entries.items():
        if (
            not name.endswith(".py")
            or Path(name).parts[0] not in ("wheel", "stdlib", "harness")
            or ".." in Path(name).parts
            or len(values) != 3
            or any(type(v) is not int for v in values)
            or values[0] < 16
            or any(v not in range(8) for v in values[1:])
        ):
            raise ValueError("Invalid module metadata")
    eligible = set(row["live_full"]["linked"])
    if not eligible or not eligible <= set(entries):
        raise ValueError("Invalid full reuse")
    for arm, item in row.items():
        rule = arm.split("_")[1]
        selection = import_cache.choose(entries, rule)
        if rule in ("large", "shared") and 2 * volume(entries, selection) > volume(
            entries, entries
        ):
            raise ValueError("Over budget")
        if item["linked"] != [n for n in selection if n in eligible]:
            raise ValueError("Inconsistent cache admission")
        files, size = item["cache"]
        if (
            type(files) is not int
            or type(size) is not int
            or files < len(item["linked"])
            or size < volume(entries, item["linked"])
        ):
            raise ValueError("Invalid final footprint")
        restore = item["restore_ns"]
        if (
            type(restore) is not int
            or restore < 0
            or (rule == "none") != (restore == 0)
        ):
            raise ValueError("Restore cost drift")
        for i, r in enumerate(item["job"]["runs"]):
            if r["writer"] is not True or r["startup_writer"] is not (i == 0):
                raise ValueError("Writer drift")


def verify(result, project):
    data, target = study.inputs(project)
    panel, old, _, _ = live.STUDIES[project]
    ids = data["target"]["ids"]
    prior = data["source"]["ids"]
    feedback = project == "index"
    oracle = result["oracle"]
    check(oracle, len(ids))
    if (
        result["packages"] != target
        or result["oracle_ns"] < oracle["process_ns"]
        or result["write_ns"] <= 0
    ):
        raise ValueError("Reference or profile drift")
    if feedback:
        known = data["rows"][0]["fixture"]
        failed = set(data["target"]["failures"])
        errors = set(data["target"]["errors"])
        literal_report.events(oracle, ids, failed, errors, 0, result["oracle_ns"])
    elif project == "mixed":
        known = live.archive(project)["rows"][0]["scout"]["job"]
    else:
        known = data["target"]["rows"][0]["scout"]
    hybrid = live.planner(study.profiles(data, project), ids, "median")
    rows = result["rows"]
    baseline = rows[0]["observed"]["oracle"]
    check(baseline, len(prior))
    source_features = rows[0]["observed"]["job"]["features"]
    targets = [r["targets"] for r in rows]
    for i, row in enumerate(blocks(targets, 6111 + list(ENVS).index(project), ARMS)):
        audit_cache(rows[i]["entries"], row)
        observed = rows[i]["observed"]
        job = observed["job"]
        if (
            observed["packages"] != (OLD if feedback else old)
            or (i > 0 and observed["oracle"] is not None)
            or observed["record_ns"] < job["wall_ns"]
            or observed["catalog_ns"] <= 0
            or any(r["writer"] is not True for r in job["runs"])
        ):
            raise ValueError("Source drift")
        expected = replay_stream(prior, panel, "scout", source_features, job)
        audit_job(job, prior, expected, inline=True)
        if project == "mixed":
            check_properties(prior, baseline["properties"], job)
        compact = learn.summary(prior, panel, job)
        if feedback:
            files = literal.rank(
                stream.order(panel, known["features"], "stream_bytes"), known["matches"]
            )
            shared = False
        else:
            files, shared = live.dispatch(compact, "robust")
        for arm, item in row.items():
            t = item["job"]
            load = item["load_ns"]
            is_live = arm.startswith("live")
            if (
                type(load) is not int
                or load < 0
                or (load == 0) != (feedback and is_live)
            ):
                raise ValueError("Read cost drift")
            if is_live:
                if (
                    t["features"] != known["features"]
                    or not 0 < t["route_ns"] < t["publish_ns"]
                ):
                    raise ValueError("Feature drift")
                if feedback and any(t[k] != known[k] for k in ("matches", "fixtures")):
                    raise ValueError("Fixture drift")
                expected = stream.replay(
                    ids,
                    files,
                    shared,
                    t["trace"],
                    t["runs"],
                    priority="dateutil" if feedback else None,
                )
            else:
                expected = hybrid
            audit_job(t, ids, expected, inline=True)
            if project == "mixed":
                check_properties(ids, oracle["properties"], t)
            if feedback:
                for shard, run in zip(t["shards"], t["runs"]):
                    literal_report.events(
                        run,
                        [ids[j] for j in shard],
                        failed,
                        errors,
                        t["publish_ns"] + run["plan_ns"],
                        t["wall_ns"],
                    )
    return data


def render(result, project):
    data = verify(result, project)
    rows = result["rows"]
    prior = [r["observed"]["record_ns"] + r["observed"]["catalog_ns"] for r in rows]
    inventories = [r["entries"] for r in rows]
    changed = sum(
        import_cache.choose(c, "large") != import_cache.choose(c, "shared")
        for c in inventories
    )
    calibration = (
        data["source"]["calibration_ns"]
        if project == "index"
        else sum(t["wall_ns"] for t in data["source"]["jobs"])
    ) + result["write_ns"]
    print(f"# D{129 + list(ENVS).index(project)} · {project} cache transfer")
    print(
        f"\nSeven scouts matched {len(data['source']['ids']):,} source verdicts and 35 target jobs matched {len(data['target']['ids']):,} verdicts."
    )
    print(
        f"\nMedian source job including telemetry and catalog {median(prior) / 1e6:.2f} ms. Catalog {median(r['observed']['catalog_ns'] for r in rows) / 1e6:.2f} ms. Hybrid calibration and vector write {calibration / 1e6:.2f} ms."
    )
    print(
        f"\nMedian ordinary inventory {median(map(len, inventories))} files, {median(volume(c, c) for c in inventories) / 2**20:.2f} MiB. Half-budget selections differed in {changed}/7 blocks."
    )
    print("""
Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|""")
    times = {}
    for arm in ARMS:
        samples = []
        for r, p in zip(rows, prior):
            t = r["targets"][arm]
            wall = t["job"]["wall_ns"] + t["restore_ns"] + t["load_ns"]
            samples.append(
                [
                    len(t["linked"]),
                    volume(r["entries"], t["linked"]) / 2**20,
                    t["restore_ns"],
                    t["load_ns"],
                    wall,
                    p + wall,
                    p + wall + (calibration if arm == "median_full" else 0),
                ]
            )
        cols = list(zip(*samples))
        times[arm] = cols[4:6]
        print(
            f"| {arm} | {median(cols[0])} | {median(cols[1]):.2f} | "
            + " | ".join(f"{median(c) / 1e6:.2f}" for c in cols[2:])
            + " |"
        )
    print("""
Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|""")
    for a, b in [("live_shared", m) for m in ARMS[:-1]] + [
        ("live_full", "live_none"),
        ("live_full", "median_full"),
    ]:
        cells = []
        for candidate, control in zip(times[a], times[b]):
            wins, gain, _, _ = live.compare(control, candidate)
            cells.append(f"{gain:.2%} ({wins})")
        print(f"| {a} | {b} | " + " | ".join(cells) + " |")
    wins, gain, _, _ = live.compare(times["live_none"][0], times["live_shared"][0])
    passed = (
        wins >= 4
        and gain >= 0.05
        and live.compare(times["live_full"][0], times["live_shared"][0])[1] >= -0.05
    )
    print(f"\nTarget criterion {'met' if passed else 'missed'}.")
    if project == "index":
        print("""
Time to feedback in ms, including restore and profile read.
Every job preserved 18 failed calls and two setup errors.

| Arm | First setup error | First failed call | First of either |
|:--|--:|--:|--:|""")
        for arm in ARMS:
            vals = []
            for r in rows:
                item = r["targets"][arm]
                job = item["job"]
                start = item["load_ns"] + item["restore_ns"]
                error = min(
                    v for run in job["runs"] for _, v in run.get("setup_ns", [])
                )
                vals.append(
                    [
                        start + error,
                        start + first(job),
                        start + literal_report.earliest(job),
                    ]
                )
            print(
                f"| {arm} | "
                + " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*vals))
                + " |"
            )
    print("""
Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|""")
    for arm in ARMS:
        cols = zip(*(metrics(r["targets"][arm])[:5] for r in rows))
        print(f"| {arm} | " + " | ".join(f"{median(c) / 1e6:.2f}" for c in cols) + " |")


if __name__ == "__main__":
    project = sys.argv[1]
    render(
        archive(project)
        if len(sys.argv) == 2
        else json.loads(Path(sys.argv[2]).read_bytes()),
        project,
    )
