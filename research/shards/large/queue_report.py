"""D48. Replay ownership and assignment order from recorded claims."""

import gzip
import json
import sys
from functools import partial
from pathlib import Path
from statistics import median

from .anchor_report import worker_spreads
from .dispatch import QUEUES, batches, replay
from .joint import ROUTERS, first
from .queue_trial import METHODS, PANEL, SOURCE, TARGET
from .replica_report import HERE, audit, read, render_table


def archive():
    with gzip.open(HERE / "queue.json.gz", "rt") as f:
        return json.load(f)


def reconstruct(source, ids, job, *, method):
    plan = batches(None if method == "fifo" else first(source), ids, method)
    return replay(plan, job["trace"], job["runs"])


def render(
    data,
    *,
    panel=PANEL,
    old=SOURCE,
    new=TARGET,
    methods=METHODS,
    seed=2073,
    routers=None,
    queues=QUEUES,
    title="D48 · SciPy queue replay",
):
    audit(
        data,
        panel,
        old,
        new,
        seed,
        routers=routers,
        methods=methods,
        joint_routers={"joint_one": ROUTERS["joint_one"]}
        if "joint_one" in methods
        else None,
        dynamic={m: partial(reconstruct, method=m) for m in queues},
    )
    render_table(
        data,
        title,
        methods=methods,
        first_only=("joint_one", *(m for m in queues if m != "fifo")),
        unprofiled=("fifo",),
    )
    cost = data["source"]["jobs"][0]["wall_ns"]
    label = (
        "Joint_one, duration and novelty" if queues == QUEUES else "Novelty and family"
    )
    print(
        f"\n{label} each charge {cost / 1e6:.2f} ms of calibration from scratch. FIFO needs no history."
    )
    rows = data["target"]["rows"]
    print("\nPaired warm ratios, ranges and queue wins.\n")
    for m in queues:
        for control in ("median", "protocol_beam"):
            ratios = [r[control]["wall_ns"] / r[m]["wall_ns"] for r in rows]
            print(
                f"* {control} / {m} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/{len(rows)} wins."
            )
    worker_spreads(rows, methods)
    known = set(data["source"]["ids"])
    ids = data["target"]["ids"]
    fresh = {i for i, n in enumerate(ids) if n not in known}
    print(
        f"\n{len(fresh)} unmatched IDs. Median claim time sums lock, log and unlock across all workers and is included in wall. Last column is median largest worker share of unmatched phase time.\n"
    )
    print("| Queue | Batches | Claim sum (ms) | Peak share |")
    print("|:--|--:|--:|--:|")
    for m in queues:
        shares = []
        costs = []
        for row in rows:
            job = row[m]
            costs.append(sum(r["dispatch_ns"] for r in job["runs"]))
            new = [
                sum(t for i, t in zip(shard, r["us"]) if i in fresh)
                for shard, r in zip(job["shards"], job["runs"])
            ]
            if sum(new):
                shares.append(max(new) / sum(new))
        peak = f"{median(shares):.1%}" if shares else "—"
        print(
            f"| {m} | {len(rows[0][m]['trace'])} | {median(costs) / 1e6:.2f} | {peak} |"
        )


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
