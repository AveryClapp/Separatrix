"""Reconstruct cache admission, source profiles and target plans offline."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from . import bytecode_study as study
from . import (
    capture_guard,
    exposure,
    import_cache,
    junit_check,
    learn,
    literal,
    literal_report,
    live,
    prefetch,
    stream,
)
from .anchor_order import RESERVED
from .bytecode_report import check_properties, metrics
from .combined_report import replay_stream
from .dependency_report import first
from .forward_report import HERE, audit_job, check
from .import_cost import fit
from .learn_report import blocks
from .transfer_cache import BACKGROUND_STUDIES, OLD, design


def archive(project, cost=False, box=False, rates=False, intact=False):
    prefix = "import_cost" if cost else "transfer_cache"
    if box:
        prefix = "box"
    if rates:
        prefix = "exposure"
    if intact:
        prefix = "intact"
    with gzip.open(HERE / f"{prefix}_{project}.json.gz", "rt") as f:
        return json.load(f)


def volume(entries, names):
    return sum(entries[n][0] for n in names)


def audit_cache(entries, row, prior=None, *, capture=False):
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
    control = "median_stock" if capture else next(k for k in row if k.endswith("_full"))
    eligible = set(row[control]["linked"])
    if not eligible or not eligible <= set(entries):
        raise ValueError("Invalid full reuse")
    for arm, item in row.items():
        rule = "compact" if capture else arm.split("_")[1]
        if rule in prefetch.BACKGROUND:
            selection = prefetch.select(entries, rule, prior)
            prefetch.audit(item, selection, eligible)
        else:
            selection = import_cache.choose(entries, rule)
        if rule in ("large", "shared") and 2 * volume(entries, selection) > volume(
            entries, entries
        ):
            raise ValueError("Over budget")
        if rule not in prefetch.BACKGROUND and item["linked"] != [
            n for n in selection if n in eligible
        ]:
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


def verify(
    result,
    project,
    cost=False,
    box=False,
    rates=False,
    intact=False,
    grouped=False,
    overlap=False,
    instrument=None,
    *,
    stopped=False,
):
    _, seed, arms = design(
        project, cost, box, rates, intact, grouped, overlap, instrument
    )
    if (cost or grouped or overlap or instrument) and int(
        max(fit(archive("index")["rows"]))
    ) != import_cache.CUTOFF:
        raise ValueError("D129 cutoff drift")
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
    if stopped:
        if instrument != "junit" or project != "mixed" or len(targets) != 4:
            raise ValueError("Unexpected D154 checkpoint")
        rng = Random(seed)
        for target_row in targets:
            expected_order = arms.copy()
            rng.shuffle(expected_order)
            if list(target_row) != expected_order:
                raise ValueError("Stopped block drift")
        checked = targets
    else:
        checked = blocks(targets, seed, arms)
    for i, row in enumerate(checked):
        audit_cache(
            rows[i]["entries"],
            row,
            rows[i]["observed"].get("order"),
            capture=bool(instrument) and instrument not in BACKGROUND_STUDIES,
        )
        if instrument == "junit":
            junit_check.audit(row, data["target"]["outcomes"])
        elif instrument == "capture":
            capture_guard.audit(row, ids)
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
            plans = {"live": (files, False)}
            if rates:
                summary = exposure.summary(prior, compact)
                plans.update(
                    {m: exposure.dispatch(summary, m) for m in exposure.METHODS}
                )
        else:
            plans = {"live": live.dispatch(compact, "robust")}
            if intact:
                plans["intact"] = live.dispatch(compact, "intact")
            if instrument in ("elastic", "quorum", "timely", "regret"):
                plans.update(
                    {m: live.dispatch(compact, m) for m in ("release", "elastic")}
                )
            if instrument == "anchor":
                plans.update(
                    {m: live.dispatch(compact, m) for m in ("anchor", "front")}
                )
            if grouped or overlap or instrument:
                plans["single"] = live.dispatch(compact, "single")
            if box or intact:
                plans.update({m: live.dispatch(compact, m) for m in ("box", "single")})
        for arm, item in row.items():
            t = item["job"]
            load = item["load_ns"]
            policy = arm.split("_")[0]
            is_live = policy != "median"
            if (
                type(load) is not int
                or load < 0
                or (load == 0) != (feedback and policy == "live")
            ):
                raise ValueError("Read cost drift")
            if is_live:
                files, shared = plans[policy]
                if (
                    t["features"] != known["features"]
                    or not 0 < t["route_ns"] < t["publish_ns"]
                ):
                    raise ValueError("Feature drift")
                if (
                    feedback
                    and policy == "live"
                    and any(t[k] != known[k] for k in ("matches", "fixtures"))
                ):
                    raise ValueError("Fixture drift")
                expected = stream.replay(
                    ids,
                    files,
                    shared,
                    t["trace"],
                    t["runs"],
                    priority="dateutil" if feedback else None,
                    reserved=RESERVED if policy in ("anchor", "front") else None,
                )
            else:
                expected = hybrid
            audit_job(t, ids, expected, inline=True)
            if project == "mixed":
                check_properties(ids, oracle["properties"], t)
            if feedback:
                for shard, run in zip(t["shards"], t["runs"]):
                    if instrument in BACKGROUND_STUDIES:
                        from .notice import audit

                        audit(run, t["wall_ns"])
                    literal_report.events(
                        run,
                        [ids[j] for j in shard],
                        failed,
                        errors,
                        t["publish_ns"] + run["plan_ns"],
                        t["wall_ns"],
                    )
    return data


def plan_changes(data, rows, panel):
    def initial(plan):
        order, split = plan
        return order[: 3 + split], split

    plans = []
    for row in rows:
        compact = learn.summary(data["source"]["ids"], panel, row["observed"]["job"])
        plans.append(
            {m: live.dispatch(compact, m) for m in ("box", "robust", "single")}
        )
    print("""
Changes out of seven blocks. Initial includes worker order and
striping. Plan includes subsequent queue order before claims.
Live uses robust dispatch.

| Candidate | Control | Plan | Initial | Split |
|:--|:--|--:|--:|--:|""")
    for a, b in (("box", "single"), ("box", "robust"), ("robust", "single")):
        pairs = [(p[a], p[b]) for p in plans]
        any_change = sum(x != y for x, y in pairs)
        start = sum(initial(x) != initial(y) for x, y in pairs)
        split = sum(x[1] != y[1] for x, y in pairs)
        print(f"| {a} | {b} | {any_change} | {start} | {split} |")


def exposure_detail(data, rows):
    known = data["rows"][0]["fixture"]
    panel = live.STUDIES["index"][0]
    ids = data["source"]["ids"]
    fixture = literal.rank(
        stream.order(panel, known["features"], "stream_bytes"), known["matches"]
    )
    failed = data["target"]["failures"]
    plans = {"live": [fixture[:3] for _ in rows]}
    for method in exposure.METHODS:
        plans[method] = []
    for row in rows:
        profile = exposure.summary(
            ids, learn.summary(ids, panel, row["observed"]["job"])
        )
        for method in exposure.METHODS:
            order, _ = exposure.dispatch(profile, method)
            plans[method].append(order[:3])
    print("""
Diagnostic only. Initial counts files by their assignment before
claims. Changes compare the unordered initial set to fixture.
Failed cases count all failed calls in the initial files, using
outcomes only for evaluation. Dispatch to failure excludes restore
and profile read. Times and case counts are medians.

| Policy | Changed blocks | Failed cases | Dispatch to failure (ms) |
|:--|--:|--:|--:|""")
    for policy, starts in plans.items():
        changes = sum(set(s) != set(fixture[:3]) for s in starts)
        counts = [sum(n.split("::", 1)[0] in s for n in failed) for s in starts]
        times = [first(r["targets"][policy + "_full"]["job"]) for r in rows]
        print(
            f"| {policy} | {changes} | {median(counts)} | {median(times) / 1e6:.2f} |"
        )


def render(result, project, cost=False, box=False, rates=False, intact=False):
    number, _, arms = design(project, cost, box, rates, intact)
    data = verify(result, project, cost, box, rates, intact)
    rows = result["rows"]
    inventories = [r["entries"] for r in rows]
    if box or rates or intact:
        note = "All schedulers restore the same eligible files."
    elif cost:
        note = f"Minimum admitted size for threshold arms {import_cache.CUTOFF + 1:,} bytes."
    else:
        changed = sum(
            import_cache.choose(c, "large") != import_cache.choose(c, "shared")
            for c in inventories
        )
        note = f"Half-budget selections differed in {changed}/7 blocks."
    title = "independent uncertainty" if box else "cache transfer"
    if rates:
        title = "dependency exposure"
    if intact:
        title = "split ablation"
    times = timing_table(result, data, project, number, arms, title, note)
    print("""
Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|""")
    if intact:
        pairs = [("intact_full", m) for m in arms[:-1]] + [
            ("box_full", "single_full"),
            ("single_full", "median_full"),
            ("box_full", "median_full"),
        ]
    elif rates:
        pairs = [("upper_full", m) for m in arms[:-1]] + [("live_full", "median_full")]
    elif box:
        pairs = [("box_full", m) for m in arms[:-1]] + [
            ("live_full", "single_full"),
            ("single_full", "median_full"),
            ("live_full", "median_full"),
        ]
    elif cost:
        pairs = [("live_bound", m) for m in arms[:4]] + [
            ("live_threaded", "live_full"),
            ("live_bounded", "live_threaded"),
            ("live_bounded", "live_bound"),
        ]
    else:
        pairs = [("live_shared", m) for m in arms[:-1]]
    if not box and not rates and not intact:
        pairs += [
            ("live_full", "live_none"),
            ("live_full", "median_full"),
        ]
    for a, b in pairs:
        cells = []
        for candidate, control in zip(times[a], times[b]):
            wins, gain, _, _ = live.compare(control, candidate)
            cells.append(f"{gain:.2%} ({wins})")
        print(f"| {a} | {b} | " + " | ".join(cells) + " |")

    def meets(candidate, control, threshold=0.05):
        wins, gain, _, _ = live.compare(times[control][0], times[candidate][0])
        return wins >= 4 and gain >= threshold

    if intact:
        passed = (
            meets("intact_full", "box_full")
            and live.compare(times["single_full"][0], times["intact_full"][0])[1]
            >= -0.02
        )
        print(f"\nIntact criterion {'met' if passed else 'missed'}.")

        def gap(item):
            values = [r["process_ns"] for r in item["job"]["runs"]]
            return max(values) - sum(values) / 3

        differences = []
        changes = 0
        for row in rows:
            a, b = (row["targets"][m] for m in ("box_full", "intact_full"))
            differences.append(gap(a) - gap(b))
            changes += len(a["job"]["trace"]) != len(b["job"]["trace"])
        print(
            f"\nSplit differed in {changes}/7 blocks. Paired median reduction in longest minus mean worker duration {median(differences) / 1e6:.2f} ms."
        )
    elif box:
        passed = meets("box_full", "median_full") and all(
            meets("box_full", arm, 0.02) for arm in ("single_full", "live_full")
        )
        robust = meets("live_full", "single_full", 0.02)
        print(f"\nBox criterion {'met' if passed else 'missed'}.")
        print(f"\nRobust versus single criterion {'met' if robust else 'missed'}.")
        plan_changes(data, rows, live.STUDIES[project][0])
    elif cost:
        passed = (
            meets("live_bound", "live_full")
            and live.compare(times["live_large"][0], times["live_bound"][0])[1] >= -0.02
        )
        threaded = meets("live_threaded", "live_full")
        print(f"\nSerial threshold criterion {'met' if passed else 'missed'}.")
        print(f"\nThreaded full criterion {'met' if threaded else 'missed'}.")
    elif not rates:
        passed = (
            meets("live_shared", "live_none")
            and live.compare(times["live_full"][0], times["live_shared"][0])[1] >= -0.05
        )
        print(f"\nTarget criterion {'met' if passed else 'missed'}.")
    if project == "index":
        print("""
Time to feedback in ms, including restore and profile read.
Every job preserved 18 failed calls and two setup errors.

| Arm | First setup error | First failed call | First of either |
|:--|--:|--:|--:|""")
        events = {}
        for arm in arms:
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
            events[arm] = list(zip(*vals))[1:]
            print(
                f"| {arm} | "
                + " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*vals))
                + " |"
            )
        if rates:
            print("""
Paired feedback savings and wins out of seven.

| Candidate | Control | First failed call | First of either |
|:--|:--|--:|--:|""")
            passed = (
                live.compare(times["live_full"][0], times["upper_full"][0])[1] >= -0.02
            )
            for a, b in pairs:
                cells = []
                for i, (candidate, control) in enumerate(zip(events[a], events[b])):
                    wins, gain, _, _ = live.compare(control, candidate)
                    cells.append(f"{gain:.2%} ({wins})")
                    if i == 0 and a == "upper_full":
                        threshold = 0.05 if b in ("live_full", "median_full") else 0.02
                        passed = passed and wins >= 4 and gain >= threshold
                print(f"| {a} | {b} | " + " | ".join(cells) + " |")
            print(f"\nUpper criterion {'met' if passed else 'missed'}.")
            exposure_detail(data, rows)
    process_table(rows, arms)


def timing_table(result, data, project, number, arms, title, note):
    rows = result["rows"]
    prior = [r["observed"]["record_ns"] + r["observed"]["catalog_ns"] for r in rows]
    inventories = [r["entries"] for r in rows]
    calibration = (
        data["source"]["calibration_ns"]
        if project == "index"
        else sum(t["wall_ns"] for t in data["source"]["jobs"])
    ) + result["write_ns"]
    print(f"# D{number} · {project} {title}")
    print(
        f"\nSeven scouts matched {len(data['source']['ids']):,} source verdicts and {7 * len(arms)} target jobs matched {len(data['target']['ids']):,} verdicts."
    )
    print(
        f"\nMedian source job including telemetry and catalog {median(prior) / 1e6:.2f} ms. Catalog {median(r['observed']['catalog_ns'] for r in rows) / 1e6:.2f} ms. Hybrid calibration and vector write {calibration / 1e6:.2f} ms."
    )
    print(
        f"\nMedian ordinary inventory {median(map(len, inventories))} files, {median(volume(c, c) for c in inventories) / 2**20:.2f} MiB. {note}"
    )
    print("""
Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|""")
    times = {}
    for arm in arms:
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
                    p + wall + (calibration if arm.startswith("median_") else 0),
                ]
            )
        cols = list(zip(*samples))
        times[arm] = cols[4:6]
        print(
            f"| {arm} | {median(cols[0])} | {median(cols[1]):.2f} | "
            + " | ".join(f"{median(c) / 1e6:.2f}" for c in cols[2:])
            + " |"
        )
    return times


def process_table(rows, arms):
    print("""
Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|""")
    for arm in arms:
        cols = zip(*(metrics(r["targets"][arm])[:5] for r in rows))
        print(f"| {arm} | " + " | ".join(f"{median(c) / 1e6:.2f}" for c in cols) + " |")


if __name__ == "__main__":
    project = sys.argv[1]
    cost = sys.argv[-1] == "--cost"
    box = sys.argv[-1] == "--box"
    rates = sys.argv[-1] == "--exposure"
    intact = sys.argv[-1] == "--intact"
    args = sys.argv[2:-1] if cost or box or rates or intact else sys.argv[2:]
    render(
        json.loads(Path(args[0]).read_bytes())
        if args
        else archive(project, cost, box, rates, intact),
        project,
        cost,
        box,
        rates,
        intact,
    )
