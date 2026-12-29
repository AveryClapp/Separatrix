"""Audit the archived schedules, timing inputs, test counts and failure identities."""

import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random
from statistics import median

from .replay import CASES, HISTORY, POLICIES, parts, schedule
from .transfer import METHODS, SUITES

HERE = Path(__file__).parent


def audit(data, transfer):
    samples, spec = data["samples"], data["spec"]
    suites = SUITES if transfer else CASES
    cases = json.loads((HISTORY / "results.json").read_text())["cases"]
    if list(samples) != list(suites) or spec["workers"] != 3:
        raise ValueError("Incomplete suites")
    counts, tasks = {}, []
    for name, runs in samples.items():
        if len(runs) != 3:
            raise ValueError("Missing profile")
        counts[name] = runs[0]["calls"]
        if counts[name] < parts(name) or (
            name in cases and counts[name] != cases[name]["tests"]
        ):
            raise ValueError("Suite size drift")
        for r in runs:
            if (
                r["calls"] != counts[name]
                or r["failures"]
                or r["chunks"] != list(range(parts(name)))
            ):
                raise ValueError("Invalid profiling result")
        setup = median(round(r["wall_ns"] / 1000) - sum(r["costs_us"]) for r in runs)
        if spec["setup"][name] != setup:
            raise ValueError("Incorrect setup charge")
        tasks.extend(
            [name, median(r["costs_us"][i] for r in runs)] for i in range(parts(name))
        )
    if spec["tasks"] != tasks:
        raise ValueError("Incorrect chunk durations")
    rng = Random(2043 if transfer else 2042)
    versions = ("fixed",) if transfer else ("bad", "fixed")
    methods = METHODS if transfer else POLICIES
    plans = {m: schedule(**spec, policy=m) for m in methods}
    if [(r["version"], r["block"]) for r in data["rows"]] != list(
        product(versions, range(7))
    ):
        raise ValueError("Incomplete block design")
    for row in data["rows"]:
        order = list(methods)
        rng.shuffle(order)
        if list(row["runs"]) != order:
            raise ValueError("Wrong randomization")
        for m, t in row["runs"].items():
            if t["plan"] != plans[m] or len(t["workers"]) != 3:
                raise ValueError("Invalid plan")
            calls, failures = Counter(), Counter()
            for w, indices in zip(t["workers"], t["plan"]["shards"]):
                if (
                    not 0
                    < sum(r["wall_ns"] for r in w["runs"])
                    <= w["elapsed_ns"]
                    <= t["wall_ns"] - t["plan_ns"]
                ):
                    raise ValueError("Clock inconsistency")
                actual = []
                for r in w["runs"]:
                    name = r["name"]
                    offset = next(i for i, (n, _) in enumerate(tasks) if n == name)
                    actual.extend(offset + i for i in r["chunks"])
                    calls[name] += r["calls"]
                    failures.update(r["failures"])
                if actual != indices:
                    raise ValueError("Execution does not match plan")
            wanted = (
                Counter(f for c in cases.values() for f in c["failures"])
                if row["version"] == "bad"
                else Counter()
            )
            if calls != Counter(counts) or failures != wanted:
                raise ValueError("Unexpected verdict")
    return sum(counts.values()), plans


def render(data, transfer):
    count, plans = audit(data, transfer)
    cost = sum(r["wall_ns"] for rows in data["samples"].values() for r in rows) / 1e6
    print(f"## D{18 if transfer else 17} · {count} items per job")
    print(
        f"\nSerial profile processes cost {cost:.1f} ms in total. Exact search visited "
        f"{plans['exact']['nodes']} states. Model optimum proven = {plans['exact']['optimal']}."
    )
    print(
        "\nWall times include planning. Ratios above 1 favor exact. Ranges span seven paired blocks."
    )
    print(
        "\n| Revision | Policy | Launches | Model ms | Plan ms | Wall ms | Policy / exact | Range | Exact wins |"
    )
    print("|:--|:--|--:|--:|--:|--:|--:|--:|--:|")
    for version in dict.fromkeys(r["version"] for r in data["rows"]):
        panel = [r["runs"] for r in data["rows"] if r["version"] == version]
        for m, plan in plans.items():
            ratios = [r[m]["wall_ns"] / r["exact"]["wall_ns"] for r in panel]
            starts = sum(len(w["runs"]) for w in panel[0][m]["workers"])
            planning = median(r[m]["plan_ns"] for r in panel) / 1e6
            elapsed = median(r[m]["wall_ns"] for r in panel) / 1e6
            wins = "—" if m == "exact" else f"{sum(x > 1 for x in ratios)}/7"
            print(
                f"| {version} | {m} | {starts} | {plan['makespan'] / 1000:.2f} | {planning:.3f} | "
                f"{elapsed:.2f} | {median(ratios):.3f} | {min(ratios):.3f}–{max(ratios):.3f} | {wins} |"
            )


if __name__ == "__main__":
    for i, name in enumerate(("results.json", "transfer.json")):
        path = Path(sys.argv[1 + i]) if len(sys.argv) == 3 else HERE / name
        if i:
            print()
        render(json.loads(path.read_text()), bool(i))
