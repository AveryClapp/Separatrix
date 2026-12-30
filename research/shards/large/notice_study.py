"""D159–161. Separate coordinator receipt from worker-local event times."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import dependency, literal, literal_report, notice, series, stream
from .forward_report import HERE, audit_job, check
from .learn_report import blocks
from .live import compare
from .run import ROOT, execute
from .transfer_cache import require

PANELS = ("series", "datetime", "index")
ARMS = ["median", "median_notify", "fixture", "fixture_notify"]


def inputs(project):
    data = literal_report.archive(project, True)
    source, failed, errors = literal_report.verify(data, project, True)
    ref = (
        dependency.reference(source)
        if project == "series"
        else {k: data["target"][k] for k in ("ids", "outcomes")}
    )
    return source, ref, failed, errors, data["rows"][0]["fixture"]


def measure(base, project):
    require(dependency.PINS)
    source, ref, _, _, _ = inputs(project)
    panel = literal.PANELS[project][0]
    start = clock()
    oracle = execute(base, panel, reference=ref, feedback_start=start)
    elapsed = clock() - start
    path = base / "history.json"
    start = clock()
    path.write_bytes(
        json.dumps(
            series.history(source, "protocol_us"), separators=(",", ":")
        ).encode()
    )
    write = clock() - start
    rng = Random(10159 + PANELS.index(project))
    rows = []
    for i in range(7):
        order = ARMS.copy()
        rng.shuffle(order)
        row = {}
        for arm in order:
            enabled = arm.endswith("_notify")
            print(i, arm, flush=True)
            if arm.startswith("median"):
                start = clock()
                profiles = json.loads(path.read_bytes())
                load = clock() - start
                job = series.inline_trial(
                    base, profiles, ref, "median", panel, feedback=True, notify=enabled
                )
            else:
                load = 0
                job = literal.trial(base, panel, ref, "fixture", None, notify=enabled)
            row[arm] = {"load_ns": load, "job": job}
        rows.append(row)
    return {
        "packages": dependency.PINS,
        "oracle": oracle,
        "oracle_ns": elapsed,
        "write_ns": write,
        "rows": rows,
    }


def verify(data, project):
    source, ref, failed, errors, known = inputs(project)
    ids = ref["ids"]
    check(data["oracle"], len(ids))
    literal_report.events(data["oracle"], ids, failed, errors, 0, data["oracle_ns"])
    if (
        data["packages"] != dependency.PINS
        or data["write_ns"] <= 0
        or data["oracle_ns"] < data["oracle"]["process_ns"]
    ):
        raise ValueError("Profile or environment drift")
    profiles = series.history(source, "protocol_us")
    hybrid = literal_report.planner(profiles, ids, "median")
    files = literal.rank(
        stream.order(literal.PANELS[project][0], known["features"], "stream_bytes"),
        known["matches"],
    )
    for row in blocks(data["rows"], 10159 + PANELS.index(project), ARMS):
        for arm, item in row.items():
            t = item["job"]
            if (
                type(item["load_ns"]) is not int
                or item["load_ns"] < 0
                or (item["load_ns"] == 0) != arm.startswith("fixture")
            ):
                raise ValueError("Load drift")
            if arm.startswith("median"):
                expected = hybrid
            else:
                if (
                    any(t[k] != known[k] for k in ("features", "fixtures", "matches"))
                    or not 0 < t["route_ns"] < t["publish_ns"]
                ):
                    raise ValueError("Route drift")
                expected = stream.replay(
                    ids, files, False, t["trace"], t["runs"], priority="dateutil"
                )
            audit_job(t, ids, expected, inline=True)
            for shard, run in zip(t["shards"], t["runs"]):
                literal_report.events(
                    run,
                    [ids[i] for i in shard],
                    failed,
                    errors,
                    t["publish_ns"] + run["plan_ns"],
                    t["wall_ns"],
                )
                if arm.endswith("_notify"):
                    notice.audit(run, t["wall_ns"])
                elif "notices" in run:
                    raise ValueError("Unexpected notification")
    return source, len(failed), len(errors)


def archive(project):
    with gzip.open(HERE / f"notice_{project}.json.gz", "rt") as f:
        return json.load(f)


def render(data, project):
    source, failed, errors = verify(data, project)
    prior = source["calibration_ns"] + data["write_ns"]
    print(f"# D{159 + PANELS.index(project)} · {project} notifications")
    print(
        f"\nAll 28 jobs matched {len(source['ids']):,} verdicts with {failed} failed calls and {errors} setup errors per job. Prior hybrid calibration and serialization took {prior / 1e6:.2f} ms."
    )
    print("""
Medians in ms. Plan and process sum workers. Preparation includes
publication. Warm wall includes the profile read. Scratch adds the
prior hybrid cost. Hook is first failed call recorded in a worker.

| Arm | Read | Prepare | Plan | Process | Hook | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|""")
    wall = {}
    calls = {}
    table = []
    for arm in ARMS:
        samples = []
        receipts = []
        delays = []
        for row in data["rows"]:
            item = row[arm]
            job = item["job"]
            load = item["load_ns"]
            end = load + job["wall_ns"]
            samples.append(
                [
                    load,
                    job["publish_ns"],
                    sum(r["plan_ns"] for r in job["runs"]),
                    sum(r["process_ns"] for r in job["runs"]),
                    load + literal_report.first(job),
                    end,
                    end + (prior if arm.startswith("median") else 0),
                ]
            )
            if arm.endswith("_notify"):
                events = [e for r in job["runs"] for e in r["notices"]]
                call = load + min(e[3] for e in events if e[1] == "call")
                first = load + min(e[3] for e in events)
                delays.extend(e[3] - e[2] for e in events)
                receipts.append(
                    [
                        call,
                        first,
                        end - call,
                        call + (prior if arm.startswith("median") else 0),
                    ]
                )
        cols = list(zip(*samples))
        wall[arm] = cols[5]
        print(f"| {arm} | " + " | ".join(f"{median(c) / 1e6:.2f}" for c in cols) + " |")
        if receipts:
            cols = list(zip(*receipts))
            calls[arm] = cols[0]
            values = [median(c) for c in cols] + [median(delays), max(delays)]
            table.append(
                f"| {arm} | "
                + " | ".join(f"{v / 1e6:.3f}" for v in values)
                + f" | {len(delays)} |"
            )
    print("""
Coordinator receipt in ms. Remaining is completion minus first
received failed call. Lag pools all delivered notices per arm.

| Arm | Call | Either | Remaining | Scratch call | Median lag | Max lag | Notices |
|:--|--:|--:|--:|--:|--:|--:|""")
    print("\n".join(table))
    wins, gain, low, high = compare(calls["median_notify"], calls["fixture_notify"])
    print(
        f"\nFixture versus hybrid received call savings {gain:.2%} with {wins}/7 wins. Paired range {low:.2%} to {high:.2%}."
    )
    passed = wins >= 4 and gain >= 0.10
    wins, gain, low, high = compare(wall["median_notify"], wall["fixture_notify"])
    print(
        f"\nWith notification, fixture versus hybrid wall savings {gain:.2%} with {wins}/7 wins. Paired range {low:.2%} to {high:.2%}."
    )
    for arm in ("median", "fixture"):
        wins, gain, *_ = compare(wall[arm], wall[arm + "_notify"])
        print(
            f"\n{arm} wall savings from enabling notification {gain:.2%} with {wins}/7 wins."
        )
        if arm == "fixture":
            passed &= gain >= -0.02
    print(f"\nPanel criterion {'met' if passed else 'missed'}.")


if __name__ == "__main__":
    name = sys.argv[1]
    if len(sys.argv) > 2:
        with (
            TemporaryDirectory(dir=ROOT / "build") as tmp,
            Path(sys.argv[2]).open("x") as f,
        ):
            result = measure(Path(tmp), name)
            json.dump(result, f, separators=(",", ":"))
    else:
        result = archive(name)
    render(result, name)
