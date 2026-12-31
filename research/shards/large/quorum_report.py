"""Audit background admission and the timestamp of provisional feedback."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from . import import_cache, live, prefetch
from .timely import choose
from .transfer_cache import BACKGROUND_STUDIES, design
from .transfer_report import HERE, process_table, timing_table, verify

PANELS = ("index", "graph", "numerical", "pooled")


def archive(project, study="quorum"):
    with gzip.open(HERE / f"{study}_{project}.json.gz", "rt") as f:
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


def deadlines(rows, arms):
    print("""
Background medians in ms and files. First counts modules in the
first pass, including any later invalidated. Busy counts existing
destinations at link time. Busy MiB counts their logical volumes.
All background arms offer exactly the quorum set.

| Arm | Launch | Duration | First | Busy | Busy MiB |
|:--|--:|--:|--:|--:|--:|""")
    for arm in arms:
        rule = arm.split("_")[1]
        if rule == "full":
            continue
        samples = []
        for row in rows:
            entries = row["entries"]
            prior = row["observed"]["order"]
            t = row["targets"][arm]
            chosen = prefetch.select(entries, "quorum", prior)
            if rule == "quorum":
                n = len(import_cache.choose(entries, "compact"))
            else:
                order, n = prefetch.deadline_plan(entries, rule, prior)
                if sorted(order) != sorted(chosen):
                    raise ValueError("Deadline selection drift")
            busy = t["collisions"]
            samples.append(
                [
                    t["launch_ns"] / 1e6,
                    t["background_ns"] / 1e6,
                    n,
                    len(busy),
                    sum(entries[f][0] for f in busy) / 2**20,
                ]
            )
        launch, duration, n, count, size = map(median, zip(*samples))
        print(f"| {arm} | {launch:.2f} | {duration:.2f} | {n} | {count} | {size:.2f} |")


def models(rows):
    print("""
Worst modeled fraction of optimal on-time value. Winner shows
the rate used to generate the selected order or merge. Changes
compare the full attempted order and batch boundary to point.

| Block | Winner | Selected | Point | Merge | Changed |
|--:|:--|--:|--:|--:|:--|""")
    for i, row in enumerate(rows, 1):
        entries = row["entries"]
        prior = row["observed"]["order"]
        selected = set(prefetch.select(entries, "quorum", prior))
        jobs = {
            name: (
                rank,
                entries[name][0] * max(1, import_cache.POPCOUNT[entries[name][2]]),
            )
            for rank, name in enumerate(prior, 1)
            if name in selected
        }
        plan, best, scores = choose(jobs)
        changed = plan != prefetch.deadline_plan(entries, "point", prior)
        label = str(best / 10) if best else "merge"
        print(
            f"| {i} | {label} | {float(scores[best]):.2%} | {float(scores[6]):.2%} | {float(scores[0]):.2%} | {'yes' if changed else 'no'} |"
        )


def render(result, project, study="quorum"):
    if study not in BACKGROUND_STUDIES:
        raise ValueError("Unknown study")
    timely = study != "quorum"
    number, _, arms = design(project, False, instrument=study)
    data = verify(result, project, instrument=study)
    rows = result["rows"]
    times = timing_table(
        result,
        data,
        project,
        number,
        arms,
        "import deadlines" if timely else "background admission",
        "Full restores serially. Other arms charge launch and residual time in Restore.",
    )
    if timely:
        deadlines(rows, arms)
        if study == "regret":
            models(rows)
            if project != "index":
                for method in ("single", "elastic"):
                    copies = []
                    for row in rows:
                        t = row["targets"][method + "_regret"]["job"]
                        copies.append(
                            1
                            + sum(len(r["collect_ns"]) for r in t["runs"])
                            - len(t["features"])
                        )
                    print(
                        f"\n{method.title()} leader widths in block order "
                        + ", ".join(map(str, copies))
                        + "."
                    )
    else:
        admission(rows, arms)
    index = project == "index"
    if index:
        feedback(
            rows, arms, times, data["source"]["calibration_ns"] + result["write_ns"]
        )
    print("\nPaired median savings and wins out of seven.\n")
    print("| Candidate | Control | Target | Pair |" + (" Call |" if index else ""))
    print("|:--|:--|--:|--:|" + ("--:|" if index else ""))
    candidate = ("live_" if index else "elastic_") + (
        "robust" if study == "timely" else study
    )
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
                and not control.startswith("single_")
            ):
                passed &= wins >= 4 and gain >= (
                    0.05 if i == 2 or control.startswith("median") else 0.02
                )
        print(f"| {candidate} | {control} | " + " | ".join(cells) + " |")
    print(f"\n{study.title()} criterion {'met' if passed else 'missed'}.")
    if timely:
        if study == "regret":
            print(
                "\nPoint versus merge repeat. Ranges give minimum and maximum paired savings."
            )
        else:
            print(
                "\nExploratory comparisons after seeing Index results. Ranges give\nminimum and maximum paired savings."
            )
        print("""
| Candidate | Control | Metric | Savings | Wins | Range |
|:--|:--|:--|--:|--:|--:|""")
        prefix = "live_" if index else "elastic_"
        comparisons = [("point", "merge")]
        if study == "timely":
            comparisons.extend([("point", "quorum"), ("merge", "quorum")])
        for a, b in comparisons:
            for label, x, y in zip(
                ("Target", "Pair", "Call"), times[prefix + a], times[prefix + b]
            ):
                wins, gain, low, high = live.compare(y, x)
                print(
                    f"| {a} | {b} | {label} | {gain:.2%} | {wins} | {low:.2%} to {high:.2%} |"
                )
    process_table(rows, arms)


if __name__ == "__main__":
    args = sys.argv[1:]
    study = args.pop()[2:] if args[-1].startswith("--") else "quorum"
    panel = args[0]
    render(
        archive(panel, study)
        if len(args) == 1
        else json.loads(Path(args[1]).read_bytes()),
        panel,
        study,
    )
