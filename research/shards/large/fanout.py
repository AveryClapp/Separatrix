"""D181. New sklearn panel with a literal argument affinity signal."""

import ast
import gzip
import json
import sys
import sysconfig
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import frame, pool, queue_sklearn, series, stream
from .forward_report import HERE, audit_job, check, verify_panel
from .frame_report import bytes_plan, planner
from .learn import encode
from .learn_report import blocks
from .live import compare
from .pool_queue_report import timing_table
from .run import FANOUT_PANEL as PANEL
from .run import ROOT, execute
from .transfer_cache import require

ARMS = ["median", "bytes", "live", "cold", "syntax"]


def hits(content):
    return sum(
        k.arg == "n_jobs"
        and isinstance(k.value, ast.Constant)
        and type(k.value.value) is int
        and k.value.value > 1
        for node in ast.walk(ast.parse(content))
        if isinstance(node, ast.Call)
        for k in node.keywords
    )


def order(features, counts):
    names = PANEL[1]
    if set(counts) != set(names) or any(
        type(v) is not int or v < 0 for v in counts.values()
    ):
        raise ValueError("Count drift")
    ranked = stream.order(PANEL, features, "stream_bytes")
    group = [f for f in names if counts[f]]
    if not group or len(group) > len(names) - 2:
        return ranked, 1
    return group + [f for f in ranked if f not in group], len(group)


def trial(base, ref, arm):
    if arm == "live":
        return stream.trial(base, ref, "stream_bytes", PANEL)
    if arm == "bytes":
        return series.trial(base, None, ref, arm, PANEL)
    counts = {}

    def dispatch(features):
        root = Path(sysconfig.get_path("platlib")) / PANEL[0]
        for f in PANEL[1]:
            source = (root / f).read_bytes()
            counts[f] = hits(source) if arm == "syntax" else source.count(b"n_jobs")
        return order(features, counts)

    job = stream.trial(base, ref, "stream_bytes", PANEL, bundle_dispatch=dispatch)
    job["counts"] = counts
    return job


def measure(base, folder, side):
    if side == "source":
        pins = pool.TARGET
        require(pins)
        source = frame.measure(base, None, panel=PANEL)
        source["packages"] = pins
        verify_panel(source, PANEL, pins)
        start = clock()
        (folder / "history.json").write_bytes(encode(frame.rebuild(source)))
        source["write_ns"] = clock() - start
        return source
    pins = queue_sklearn.TARGET
    require(pins)
    start = clock()
    oracle = execute(base, PANEL)
    elapsed = clock() - start
    ref = {k: oracle.pop(k) for k in ("ids", "outcomes")}
    data = {**ref, "packages": pins, "oracle": oracle, "oracle_ns": elapsed, "rows": []}
    verify_panel(data, PANEL, pins)
    rng = Random(10181)
    for i in range(7):
        arms = ARMS.copy()
        rng.shuffle(arms)
        row = {}
        for arm in arms:
            print(i, arm, flush=True)
            load = 0
            if arm == "median":
                start = clock()
                profile = json.loads((folder / "history.json").read_bytes())
                load = clock() - start
                job = series.trial(base, profile, ref, arm, PANEL)
            else:
                job = trial(base, ref, arm)
            row[arm] = {"load_ns": load, "job": job}
        data["rows"].append(row)
    return data


def archive():
    with gzip.open(HERE / "fanout.json.gz", "rt") as f:
        return json.load(f)


def verify(data):
    source, target = data["source"], data["target"]
    for panel, versions in [(source, pool.TARGET), (target, queue_sklearn.TARGET)]:
        verify_panel(panel, PANEL, versions)
        check(panel["oracle"], len(panel["ids"]))
        if panel["oracle_ns"] < panel["oracle"]["process_ns"]:
            raise ValueError("Uncharged oracle")
    profile = frame.rebuild(source)
    if source["write_ns"] <= 0:
        raise ValueError("Uncharged serialization")
    for job in source["jobs"]:
        if job["sizes"] != source["jobs"][0]["sizes"]:
            raise ValueError("Calibration drift")
        audit_job(
            job, source["ids"], bytes_plan(job, source["ids"], PANEL), inline=True
        )
    ids = target["ids"]
    hybrid = planner(profile, ids, "median")
    first = target["rows"][0]
    sizes = first["bytes"]["job"]["sizes"]
    features = {f: [v] for f, v in sizes.items()}
    signals = {arm: first[arm]["job"]["counts"] for arm in ("syntax", "cold")}
    for row in blocks(target["rows"], 10181, ARMS):
        for arm, item in row.items():
            job = item["job"]
            if item["load_ns"] < 0 or bool(item["load_ns"]) != (arm == "median"):
                raise ValueError("Load drift")
            if arm == "median":
                expected = hybrid
            elif arm == "bytes":
                if job["sizes"] != sizes:
                    raise ValueError("Byte drift")
                expected = bytes_plan(job, ids, PANEL)
            else:
                if (
                    job["features"] != features
                    or not 0 < job["route_ns"] < job["publish_ns"]
                ):
                    raise ValueError("Feature drift")
                if arm == "live":
                    files, n = stream.order(PANEL, features, "stream_bytes"), None
                else:
                    if job["counts"] != signals[arm]:
                        raise ValueError("Signal drift")
                    files, n = order(features, signals[arm])
                expected = stream.replay(
                    ids, files, False, job["trace"], job["runs"], bundle=n
                )
            audit_job(job, ids, expected, inline=True)
    return signals


def render(data):
    signals = verify(data)
    source, target = data["source"], data["target"]
    ids = target["ids"]
    known = set(source["ids"])
    fresh = {i for i, v in enumerate(ids) if v not in known}
    marked = {i for i, v in enumerate(ids) if signals["syntax"][v.split("::", 1)[0]]}
    prior = sum(j["wall_ns"] for j in source["jobs"]) + source["write_ns"]
    print("# D181 · new scikit-learn files")
    print(
        f"\nAll 35 targets matched {len(ids):,} verdicts, {len(fresh)} IDs new. Hybrid calibration on {len(known):,} source cases including serialization cost {prior / 1e6:.2f} ms. Signal refers to the syntax group."
    )
    print("\n| File | Text | Syntax |\n|:--|--:|--:|")
    for f in PANEL[1]:
        print(f"| {f} | {signals['cold'][f]} | {signals['syntax'][f]} |")
    times = timing_table(
        target,
        ARMS,
        {arm: prior if arm == "median" else 0 for arm in ARMS},
        marked,
        fresh,
    )
    passed = True
    for control in ARMS[:-1]:
        wins, gain, low, high = compare(times[control][0], times["syntax"][0])
        sw, sg, *_ = compare(times[control][1], times["syntax"][1])
        print(
            f"| syntax | {control} | {gain:.2%} ({wins}) | {low:.2%} to {high:.2%} | {sg:.2%} ({sw}) |"
        )
        passed &= wins >= 4 and gain >= (0.02 if control == "cold" else 0.05)
    for a, b in (("live", "median"), ("cold", "live")):
        wins, gain, low, high = compare(times[b][0], times[a][0])
        print(
            f"\nExploratory {a} versus {b} paired warm savings {gain:.2%} in {wins}/7 wins, range {low:.2%} to {high:.2%}."
        )
    print(f"\nCriterion {'met' if passed else 'missed'}.")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        render(archive())
    else:
        folder = Path(sys.argv[1])
        side = sys.argv[2]
        if side == "source":
            folder.mkdir()
        elif side != "target":
            raise ValueError(side)
        with (
            TemporaryDirectory(dir=ROOT / "build") as tmp,
            (folder / f"{side}.json").open("xb") as f,
        ):
            f.write(encode(measure(Path(tmp), folder, side)))
        if side == "target":
            render(
                {
                    s: json.loads((folder / f"{s}.json").read_bytes())
                    for s in ("source", "target")
                }
            )
