"""D48. Compare queues with full static plans and partial collection."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter_ns as clock

from .dispatch import QUEUES, batches, replay
from .geometry import PANEL, SOURCE, TARGET, main
from .geometry import job as baseline
from .joint import first
from .replica import METHODS as CONTROLS
from .run import execute

METHODS = [*CONTROLS, "joint_one", *QUEUES]


def job(base, source, ref, method, panel):
    if method not in (*QUEUES, "family"):
        return baseline(base, source, ref, method, panel)
    start = clock()
    log = base / "claims.bin"
    log.write_bytes(b"")
    path = base / "queue.json"
    profile = None
    if method != "fifo":
        profile = first(source)
        path.write_text(json.dumps(profile))
    published = clock()

    def worker(w):
        return execute(
            base,
            panel,
            reference=ref,
            inline={
                "queue": str(log),
                "method": method,
                "worker": w,
                "source": str(path) if profile else None,
            },
        )

    with ThreadPoolExecutor(max_workers=3) as pool:
        runs = list(pool.map(worker, range(3)))
    trace = list(log.read_bytes())
    plan = batches(profile, ref["ids"], method)
    shards = replay(plan, trace, runs)
    for w, run in enumerate(runs):
        if run.pop("batches") != plan or run.pop("shards")[w] != shards[w]:
            raise ValueError("Queue disagreement")
    if sorted(i for shard in shards for i in shard) != list(range(len(ref["ids"]))):
        raise ValueError("Queue coverage drift")
    return {
        "trace": trace,
        "runs": runs,
        "shards": shards,
        "publish_ns": published - start,
        "wall_ns": clock() - start,
    }


if __name__ == "__main__":
    main(
        Path(sys.argv[1]),
        panel=PANEL,
        methods=METHODS,
        seed=2073,
        job=job,
        old=SOURCE,
        new=TARGET,
    )
