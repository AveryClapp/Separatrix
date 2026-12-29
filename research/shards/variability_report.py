"""Validate D21 assignments, failure timing and stage measurements."""

import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .variability import FAIL, METHODS, plan

HERE = Path(__file__).parent


def audit(data):
    samples, ids, rows = data["samples"], data["ids"], data["rows"]
    prior = list(samples[0]["times"])
    if (
        len(samples) != 3
        or len(rows) != 14
        or [n for n in ids if n != FAIL] != prior
        or ids.count(FAIL) != 1
        or len(set(ids)) != len(ids)
    ):
        raise ValueError("Incomplete panel")
    if data["calibration_ns"] < sum(s["elapsed_ns"] for s in samples):
        raise ValueError("Missing calibration")
    for s in samples:
        if (
            list(s["times"]) != prior
            or s["failure_ns"] is not None
            or min(s["times"].values()) < 0
        ):
            raise ValueError("Parent drift")
    rng = Random(2046)
    plans = {m: plan(samples, ids, m) for m in METHODS}
    for i, row in enumerate(rows):
        methods = list(METHODS)
        rng.shuffle(methods)
        if (
            row["version"] != ("bad" if i < 7 else "fixed")
            or list(row["runs"]) != methods
        ):
            raise ValueError("Block drift")
        for m, t in row["runs"].items():
            if t["plan"] != plans[m] or len(t["runs"]) != 3:
                raise ValueError("Plan drift")
            prefix = t["collect_ns"] + t["plan_ns"]
            if min(t["collect_ns"], t["plan_ns"]) <= 0:
                raise ValueError("Invalid overhead")
            for run, shard in zip(t["runs"], plans[m]["shards"]):
                if (
                    list(run["times"]) != [ids[j] for j in shard]
                    or min(run["times"].values()) < 0
                ):
                    raise ValueError("Item drift")
                if not 0 < run["elapsed_ns"] <= t["wall_ns"] - prefix:
                    raise ValueError("Process timing drift")
                failure = run["failure_ns"]
                if i < 7 and FAIL in run["times"]:
                    if not failure or not prefix < failure < t["wall_ns"]:
                        raise ValueError("Missing failure")
                elif failure is not None:
                    raise ValueError("Unexpected failure")


def first(t):
    return next(r["failure_ns"] for r in t["runs"] if r["failure_ns"] is not None)


def render(data):
    audit(data)
    cold = data["calibration_ns"]
    print("# D21 · Tenacity transfer")
    print(
        f"\n{len(data['ids'])} target tests per job. Three parent profiles cost {cold / 1e6:.2f} ms together."
    )
    print(
        "\nMedians in ms. Cold includes calibration. Failure is the first failed call report inside pytest."
    )
    print(
        "\n| Revision | Method | Collect | Plan | Execute and verify | Wall | Cold wall | Failure | Cold failure |"
    )
    print("|:--|:--|--:|--:|--:|--:|--:|--:|--:|")
    comparisons = []
    for v in ("bad", "fixed"):
        rows = [r["runs"] for r in data["rows"] if r["version"] == v]
        for m in METHODS:
            runs = [r[m] for r in rows]
            values = [
                [
                    t["collect_ns"],
                    t["plan_ns"],
                    t["wall_ns"] - t["collect_ns"] - t["plan_ns"],
                    t["wall_ns"],
                    t["wall_ns"] + cold,
                ]
                for t in runs
            ]
            cells = [f"{median(col) / 1e6:.3f}" for col in zip(*values)]
            cells.extend(
                [
                    f"{(median(first(t) for t in runs) + extra) / 1e6:.3f}"
                    for extra in (0, cold)
                ]
                if v == "bad"
                else ["—", "—"]
            )
            print("|", v, "|", m, "|", " | ".join(cells), "|")
        comparisons.append(
            (
                v + " wall, new / envelope",
                [r["new"]["wall_ns"] / r["envelope"]["wall_ns"] for r in rows],
            )
        )
        if v == "bad":
            comparisons.append(
                (
                    "failure, median / new",
                    [first(r["median"]) / first(r["new"]) for r in rows],
                )
            )
    print(
        "\nPaired ratios before calibration. Wins favor the denominator. Brackets give observed ranges.\n"
    )
    for label, ratios in comparisons:
        print(
            f"* {label} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "variability.json"
    render(json.loads(path.read_text()))
