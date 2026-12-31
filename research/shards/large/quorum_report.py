"""Audit background admission and the timestamp of provisional feedback."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from . import import_cache, live, prefetch
from .transfer_cache import design
from .transfer_report import HERE, process_table, timing_table, verify

PANELS = ("index", "graph", "numerical", "pooled")


def archive(project):
    with gzip.open(HERE / f"quorum_{project}.json.gz", "rt") as f:
        return json.load(f)


def admission(rows, arms):
    print("""
Background medians in ms and files. Launch includes selection.
Duration overlaps worker runtime. Extras count offered files after
the core, linked extras exclude invalidations and collisions, and
busy counts extras with an existing destination. A link does not
prove that the worker used it.

| Arm | Launch | Duration | Extras | Linked extras | Busy |
|:--|--:|--:|--:|--:|--:|""")
    changes = []
    for row in rows:
        entries = row["entries"]
        order = row["observed"]["order"]
        half = prefetch.select(entries, "half", order)
        quorum = prefetch.select(entries, "quorum", order)
        changes.append(len(set(half) - set(quorum)))
    for arm in arms:
        rule = arm.split("_")[1]
        if rule == "full":
            continue
        samples = []
        for row in rows:
            t = row["targets"][arm]
            entries = row["entries"]
            order = row["observed"]["order"]
            selected = prefetch.select(entries, rule, order)
            core = prefetch.select(entries, "early", order)
            extras = set(selected[len(core) :])
            if selected[: len(core)] != core or any(
                entries[f][0] > import_cache.CUTOFF for f in extras
            ):
                raise ValueError("Core displaced")
            samples.append(
                [
                    t["launch_ns"] / 1e6,
                    t["background_ns"] / 1e6,
                    len(extras),
                    len(extras.intersection(t["linked"])),
                    len(extras.intersection(t["collisions"])),
                ]
            )
        launch, duration, n, linked, busy = map(median, zip(*samples))
        print(f"| {arm} | {launch:.2f} | {duration:.2f} | {n} | {linked} | {busy} |")
    print(
        f"\nQuorum removed a median {median(changes)} files from half. Selection changed in {sum(bool(n) for n in changes)}/7 blocks."
    )


def feedback(rows, arms, times, calibration):
    print("""
Coordinator receipt in ms. Include launch or serial restore and
profile read. Scratch call adds scout and prior hybrid calibration
where applicable. Lag pools individual worker notices. All jobs
preserved 18 failed calls and two setup errors.

| Arm | Call | Setup | Either | Scratch call | Median lag | Max lag |
|:--|--:|--:|--:|--:|--:|--:|""")
    for arm in arms:
        samples = []
        lags = []
        for row in rows:
            t = row["targets"][arm]
            start = t.get("launch_ns", t["restore_ns"]) + t["load_ns"]
            events = [e for run in t["job"]["runs"] for e in run["notices"]]
            call, setup = [
                start + min(e[3] for e in events if e[1] == phase)
                for phase in ("call", "setup")
            ]
            lags.extend(e[3] - e[2] for e in events)
            scratch = (
                call + row["observed"]["record_ns"] + row["observed"]["catalog_ns"]
            )
            samples.append(
                [
                    call,
                    setup,
                    min(call, setup),
                    scratch + (calibration if arm.startswith("median") else 0),
                ]
            )
        cols = list(zip(*samples))
        times[arm].append(cols[0])
        values = [median(c) for c in cols] + [median(lags), max(lags)]
        print("| " + arm + " | " + " | ".join(f"{n / 1e6:.3f}" for n in values) + " |")


def render(result, project):
    number, _, arms = design(project, False, instrument="quorum")
    data = verify(result, project, instrument="quorum")
    rows = result["rows"]
    times = timing_table(
        result,
        data,
        project,
        number,
        arms,
        "background admission",
        "Full restores serially. Other arms charge launch and residual time in Restore.",
    )
    admission(rows, arms)
    index = project == "index"
    if index:
        feedback(
            rows, arms, times, data["source"]["calibration_ns"] + result["write_ns"]
        )
    print("\nPaired median savings and wins out of seven.\n")
    print("| Candidate | Control | Target | Pair |" + (" Call |" if index else ""))
    print("|:--|:--|--:|--:|" + ("--:|" if index else ""))
    candidate = "live_quorum" if index else "elastic_quorum"
    passed = True
    for control in arms:
        if control == candidate:
            continue
        cells = []
        for i, (a, b) in enumerate(zip(times[candidate], times[control])):
            wins, gain, *_ = live.compare(b, a)
            cells.append(f"{gain:.2%} ({wins})")
            if (
                i != 1
                and control.split("_")[1] != "full"
                and control != "single_quorum"
            ):
                passed &= wins >= 4 and gain >= (
                    0.05 if i == 2 or control.startswith("median") else 0.02
                )
        print(f"| {candidate} | {control} | " + " | ".join(cells) + " |")
    print(f"\nQuorum criterion {'met' if passed else 'missed'}.")
    process_table(rows, arms)


if __name__ == "__main__":
    panel = sys.argv[1]
    render(
        archive(panel)
        if len(sys.argv) == 2
        else json.loads(Path(sys.argv[2]).read_bytes()),
        panel,
    )
