"""D192. Measure the impact of prefix order after dateutil fixture priority."""

import sys
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from . import (
    dependency,
    literal,
    literal_report,
    notice,
    notice_study,
    series,
    steal,
    stream,
)
from .forward_report import audit_job, check
from .frontier import ARMS, CALIBRATED, order
from .frontier_report import archive, clocks, schedules
from .learn import encode
from .learn_report import blocks
from .live import compare
from .pool_queue_report import timing_table
from .run import ROOT

PANEL = literal.PANELS["index"][0]


def trial(base, panel, ref, arm, profile):
    if arm == "median":
        return series.inline_trial(
            base, profile, ref, arm, panel, feedback=True, notify=True
        )
    return literal.trial(
        base,
        panel,
        ref,
        "fixture",
        None,
        notify=True,
        ranking=lambda values: order(panel, values, profile, arm),
    )


def measure(base):
    raw, ref, *_ = notice_study.inputs("index")
    return steal.experiment(
        (PANEL, raw, ref, dependency.PINS),
        base,
        10192,
        ARMS,
        CALIBRATED,
        trial,
        feedback=True,
        extract=lambda r: series.history(r, "protocol_us"),
    )


def verify(data):
    raw, ref, failed, errors, known = notice_study.inputs("index")
    ids = ref["ids"]
    check(data["oracle"], len(ids))
    literal_report.events(data["oracle"], ids, failed, errors, 0, data["oracle_ns"])
    if (
        data["packages"] != dependency.PINS
        or data["oracle_ns"] < data["oracle"]["process_ns"]
        or data["write_ns"] <= 0
    ):
        raise ValueError("Reference drift")
    profile = series.history(raw, "protocol_us")
    hybrid = literal_report.planner(profile, ids, "median")
    queues = {
        a: literal.rank(q, known["matches"])
        for a, q in schedules(PANEL, known["features"], profile).items()
    }
    warnings = []
    for i, row in enumerate(blocks(data["rows"], 10192, ARMS), 1):
        for arm, item in row.items():
            if clocks(item, calibrated=arm in CALIBRATED):
                warnings.append((i, arm))
            job = item["job"]
            if arm == "median":
                expected = hybrid
            else:
                if (
                    any(job[k] != known[k] for k in ("features", "matches", "fixtures"))
                    or not 0 < job["route_ns"] < job["publish_ns"]
                ):
                    raise ValueError("Fixture drift")
                expected = stream.replay(
                    ids,
                    queues[arm],
                    False,
                    job["trace"],
                    job["runs"],
                    priority="dateutil",
                )
            audit_job(job, ids, expected, inline=True)
            for shard, run in zip(job["shards"], job["runs"]):
                literal_report.events(
                    run,
                    [ids[i] for i in shard],
                    failed,
                    errors,
                    job["publish_ns"] + run["plan_ns"],
                    job["wall_ns"],
                )
                notice.audit(run, job["wall_ns"])
    return (
        raw["calibration_ns"] + data["write_ns"],
        ids,
        failed,
        errors,
        queues,
        warnings,
    )


def render(data):
    cost, ids, failed, errors, queues, warnings = verify(data)
    prior = {a: cost if a in CALIBRATED else 0 for a in ARMS}
    print("# D192 · pandas Index failure feedback")
    print(
        f"\nAll 28 jobs matched {len(ids):,} verdicts with {len(failed)} failed calls and {len(errors)} setup errors each. Calibration and writing cost {cost / 1e6:.2f} ms."
    )
    print(
        f"\nClock differences over one second retained in all comparisons — {warnings or 'none'}."
    )
    print("""
Median coordinator receipt times in ms, including profile read.
Either includes setup errors. Scratch adds calibration to call.
First files follow fixture priority.

| Arm | Call | Either | Scratch | First files |
|:--|--:|--:|--:|:--|""")
    calls = {}
    for arm in ARMS:
        calls[arm] = []
        either = []
        for row in data["rows"]:
            item = row[arm]
            notices = [e for run in item["job"]["runs"] for e in run["notices"]]
            calls[arm].append(
                item["load_ns"] + min(e[3] for e in notices if e[1] == "call")
            )
            either.append(item["load_ns"] + min(e[3] for e in notices))
        warm = median(calls[arm])
        prefix = ", ".join(f"`{f}`" for f in queues.get(arm, [])[:3]) or "—"
        print(
            f"| {arm} | {warm / 1e6:.2f} | {median(either) / 1e6:.2f} | {(warm + prior[arm]) / 1e6:.2f} | {prefix} |"
        )
    print(
        "\nSignal covers failed calls and setup errors. All IDs were present in calibration."
    )
    marked = {i for i, v in enumerate(ids) if v in failed or v in errors}
    times = timing_table(data, ARMS, prior, marked, set())
    passed = True
    for metric in ("wall", "call"):
        for arm in ARMS[:-1]:
            left, right = (
                (times[arm][0], times["frontier"][0])
                if metric == "wall"
                else (calls[arm], calls["frontier"])
            )
            wins, gain, lo, hi = compare(left, right)
            sw, sg, *_ = compare(
                [x + prior[arm] for x in left], [x + cost for x in right]
            )
            print(
                f"| frontier {metric} | {arm} | {gain:.2%} ({wins}) | {lo:.2%} to {hi:.2%} | {sg:.2%} ({sw}) |"
            )
            passed &= wins >= 4 and gain >= (
                0.05 if arm == "median" or metric == "call" else 0.02
            )
    print(f"\nJoint criterion {'met' if passed else 'missed'}.")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        render(archive("index"))
    else:
        with (
            TemporaryDirectory(dir=ROOT / "build") as tmp,
            Path(sys.argv[1]).open("xb") as f,
        ):
            data = measure(Path(tmp))
            f.write(encode(data))
        render(data)
