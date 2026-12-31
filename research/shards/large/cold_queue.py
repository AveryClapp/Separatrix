"""D182. Isolate how much cold placement gains from setup grouping."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import pool_queue, stream
from .forward_report import HERE, audit_job, check
from .frame_report import bytes_plan
from .learn import encode
from .learn_report import blocks
from .live import compare
from .pool_queue_report import timing_table
from .pool_signal import PANEL, TARGET, inputs
from .run import ROOT, execute
from .transfer_cache import require

ARMS = ["bytes", "live", "cold"]


def measure(base):
    require(TARGET)
    _, ref, _ = inputs()
    start = clock()
    oracle = execute(base, PANEL, reference=ref)
    elapsed = clock() - start
    rng = Random(10182)
    rows = []
    for i in range(7):
        arms = ARMS.copy()
        rng.shuffle(arms)
        row = {}
        for arm in arms:
            print(i, arm, flush=True)
            if arm == "live":
                job = stream.trial(base, ref, "stream_bytes", PANEL)
            else:
                job = pool_queue.trial(base, None, ref, arm)
            row[arm] = {"job": job, "load_ns": 0}
        rows.append(row)
    return {"packages": TARGET, "oracle": oracle, "oracle_ns": elapsed, "rows": rows}


def archive():
    with gzip.open(HERE / "cold_queue.json.gz", "rt") as f:
        return json.load(f)


def verify(data):
    history, ref, _ = inputs()
    ids = ref["ids"]
    check(data["oracle"], len(ids))
    if data["packages"] != TARGET or data["oracle_ns"] < data["oracle"]["process_ns"]:
        raise ValueError("Reference drift")
    rows = data["rows"]
    if not rows:
        raise ValueError("Missing jobs")
    counts = rows[0]["cold"]["job"]["counts"]
    sizes = rows[0]["bytes"]["job"]["sizes"]
    features = {f: [v] for f, v in sizes.items()}
    for row in blocks(rows, 10182, ARMS):
        for arm, item in row.items():
            if item["load_ns"] != 0:
                raise ValueError("Unexpected read")
            t = item["job"]
            if arm == "bytes":
                if t["sizes"] != sizes:
                    raise ValueError("Byte drift")
                expected = bytes_plan(t, ids, PANEL)
            else:
                if t["features"] != features or not 0 < t["route_ns"] < t["publish_ns"]:
                    raise ValueError("Feature drift")
                if arm == "cold":
                    if t["counts"] != counts:
                        raise ValueError("Signal drift")
                    files, n = pool_queue.order(None, features, counts, "cold")
                else:
                    files, n = stream.order(PANEL, features, "stream_bytes"), None
                expected = stream.replay(
                    ids, files, False, t["trace"], t["runs"], bundle=n
                )
            audit_job(t, ids, expected, inline=True)
    known = set(history["ids"])
    return (
        ids,
        {i for i, v in enumerate(ids) if v not in known},
        {i for i, v in enumerate(ids) if counts[v.split("::", 1)[0]]},
    )


def render(data):
    ids, fresh, marked = verify(data)
    print("# D182 · cold scikit-learn replication")
    print(
        f"\nAll 21 jobs matched {len(ids):,} verdicts. No scheduler uses timing history. Signal covers {len(marked):,} cases and new covers {len(fresh)}."
    )
    times = timing_table(data, ARMS, dict.fromkeys(ARMS, 0), marked, fresh)
    passed = True
    for a, b in (("cold", "bytes"), ("cold", "live"), ("live", "bytes")):
        wins, gain, low, high = compare(times[b][0], times[a][0])
        print(
            f"| {a} | {b} | {gain:.2%} ({wins}) | {low:.2%} to {high:.2%} | {gain:.2%} ({wins}) |"
        )
        if a == "cold":
            passed &= wins >= 4 and gain >= (0.05 if b == "bytes" else 0.02)
    print(f"\nGrouping criterion {'met' if passed else 'missed'}.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with (
            TemporaryDirectory(dir=ROOT / "build") as tmp,
            Path(sys.argv[1]).open("xb") as f,
        ):
            result = measure(Path(tmp))
            f.write(encode(result))
    else:
        result = archive()
    render(result)
