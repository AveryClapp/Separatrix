"""Audit D23 release transfer, recomputing plans from source observations."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .forward import FILES, METHODS, SOURCE, TARGET, assign
from .report import HERE, check, stages


def read(folder=None):
    if folder is None:
        with gzip.open(HERE / "forward.json.gz", "rt") as f:
            return json.load(f)
    return {
        p: {
            kind: json.loads((folder / f"{p}-{kind}.json").read_text())
            for kind in ("source", "target")
        }
        for p in FILES
    }


def verify_panel(d, project, versions):
    ids = d["ids"]
    if (
        d["packages"] != versions
        or len(set(ids)) != len(ids)
        or len(d["outcomes"]) != len(ids)
    ):
        raise ValueError("Invalid panel")
    files = project[1] if isinstance(project, tuple) else FILES[project]
    if {n.split("::")[0] for n in ids} != set(files):
        raise ValueError("File drift")
    for phases in d["outcomes"]:
        if [p[0] for p in phases] not in (
            ["setup", "call", "teardown"],
            ["setup", "teardown"],
        ) or any(p[1] not in ("passed", "skipped") for p in phases):
            raise ValueError("Invalid phase outcomes")
        if len(phases) == 2 and phases[0][1] != "skipped":
            raise ValueError("Missing call")


def audit(data):
    if list(data) != list(FILES):
        raise ValueError("Missing project")
    rng = Random(2048)
    for project, pair in data.items():
        source, target = verify_pair(pair, project)
        audit_rows(source, target["ids"], target["rows"], rng, METHODS, assign)


def verify_pair(pair, project, source_versions=SOURCE, target_versions=TARGET):
    source, target = pair["source"], pair["target"]
    verify_panel(source, project, source_versions)
    verify_panel(target, project, target_versions)
    samples = source["samples"]
    if len(samples) != 3 or source["calibration_ns"] < sum(
        s["process_ns"] for s in samples
    ):
        raise ValueError("Invalid calibration")
    for s in samples:
        check(s, len(source["ids"]))
        if len(s["protocol_us"]) != len(s["us"]) or any(
            a + 2 < b for a, b in zip(s["protocol_us"], s["us"])
        ):
            raise ValueError("Invalid protocol timings")
    ids = target["ids"]
    check(target["oracle"], len(ids))
    if target["oracle_ns"] < target["oracle"]["process_ns"] or len(target["rows"]) != 7:
        raise ValueError("Incomplete target measurements")
    return source, target


def audit_rows(
    source, ids, rows, rng, methods, planner, *, inline_methods=(), dynamic=None
):
    if len(rows) != 7:
        raise ValueError("Missing blocks")
    dynamic = dynamic or {}
    plans = {m: planner(source, ids, m) for m in methods if m not in dynamic}
    for row in rows:
        order = methods.copy()
        rng.shuffle(order)
        if list(row) != order:
            raise ValueError("Block drift")
        for m, t in row.items():
            expected = dynamic[m](source, ids, t) if m in dynamic else plans[m]
            if t["shards"] != expected or sorted(
                i for s in t["shards"] for i in s
            ) != list(range(len(ids))):
                raise ValueError("Plan drift")
            if m in inline_methods:
                overhead = t["publish_ns"]
                if overhead <= 0 or any(
                    not 0 < r["plan_ns"] < r["process_ns"] for r in t["runs"]
                ):
                    raise ValueError("Invalid inline timing")
            else:
                overhead = t["collect_ns"] + t["plan_ns"]
                if min(t["plan_ns"], t["collect_ns"]) <= 0:
                    raise ValueError("Missing stage")
            if len(t["runs"]) != 3:
                raise ValueError("Missing stage")
            for shard, run in zip(t["shards"], t["runs"]):
                check(run, len(shard))
                if t["wall_ns"] < overhead + run["process_ns"]:
                    raise ValueError("Uncharged stage")


def render(data):
    audit(data)
    print("# D23 · cross-release transfer")
    print(
        "\nMedians in milliseconds. Cold includes three serial source profiles. Both policies pay for target collection. The independent serial oracle is for validation only."
    )
    for p, pair in data.items():
        source, target = pair["source"], pair["target"]
        prior, current = set(source["ids"]), set(target["ids"])
        cold = source["calibration_ns"]
        skips = sum(
            any(phase[1] == "skipped" for phase in phases)
            for phases in target["outcomes"]
        )
        print(f"\n## {p} {SOURCE[p]} → {TARGET[p]}")
        print(
            f"\n{len(current)} target IDs, {len(current - prior)} new, {len(prior - current)} removed, {skips} skipped or expected failures."
        )
        print(
            f"\nCalibration {cold / 1e6:.1f} ms. Serial target oracle {target['oracle_ns'] / 1e6:.1f} ms."
        )
        print(
            "\n| Method | Collect | Plan | Items | Residual | Longest worker | Warm | Cold |"
        )
        print("|:--|--:|--:|--:|--:|--:|--:|--:|")
        for m in METHODS:
            runs = [r[m] for r in target["rows"]]
            metrics = [[t["collect_ns"], *stages(t), cold + t["wall_ns"]] for t in runs]
            print(
                "|",
                m,
                "|",
                " | ".join(f"{median(col) / 1e6:.2f}" for col in zip(*metrics)),
                "|",
            )
        gaps = []
        for row in target["rows"]:
            times = [r["process_ns"] for r in row["hybrid"]["runs"]]
            gaps.append(max(times) - sum(times) / len(times))
        print(
            f"\nHybrid process imbalance (longest minus mean, median over pairs) {median(gaps) / 1e6:.2f} ms."
        )
        ratios = [
            r["hybrid"]["wall_ns"] / r["protocol"]["wall_ns"] for r in target["rows"]
        ]
        print(
            f"\nMedian paired hybrid / protocol {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}]. Protocol won {sum(x > 1 for x in ratios)}/7 pairs."
        )


if __name__ == "__main__":
    render(read(Path(sys.argv[1]) if len(sys.argv) > 1 else None))
