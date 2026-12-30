"""Audit full worker replay traces before summarizing the reliability gate."""

import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

from .unicode_study import FOCAL, HERE, RELEASES
from .worker_history import design, references, schedule, validate


def archive():
    with gzip.open(HERE / "worker_history.jsonl.gz", "rt") as f:
        return [json.loads(line) for line in f]


def render(jobs):
    cells = list(design())
    if len(jobs) != len(cells):
        raise ValueError("Incomplete history")
    rows, data = references()
    totals = defaultdict(list)
    differences = []
    for cell, job in zip(cells, jobs):
        _, side, order = cell
        if job["cell"] != list(cell) or not 0 < job["plan_ns"] < job["wall_ns"]:
            raise ValueError("History design drift")
        ref = data[side]
        shards = schedule(rows, ref, cell)
        changes = validate(ref, shards, job)
        for worker, pos, name in changes:
            differences.append((cell, worker, pos, name))
        focal = ref["ids"].index(FOCAL + "[index]")
        before = next(shard.index(focal) for shard in shards if focal in shard)
        runs = job["runs"]
        process = max(r["process_ns"] for r in runs)
        if job["plan_ns"] + process > job["wall_ns"]:
            raise ValueError("Worker clock drift")
        totals[side, order].append(
            [
                before,
                job["plan_ns"],
                sum(sum(r["collect_ns"]) for r in runs),
                process,
                job["wall_ns"],
                len(changes),
            ]
        )
    print("""# D157 · worker history replay

Seven jobs per row. Prior cases count executions on the focal
worker before the Index variant. Times are medians in ms. Plan
covers reconstructing the fixed placement. Collection sums three
workers. Process is the longest worker. Wall includes preparation
and checking observed execution order. Drift counts all cases with
any phase disagreement across the seven jobs.

| Release | Order | Cases per job | Prior cases | Plan | Collection | Process | Wall | Drift |
|:--|:--|--:|--:|--:|--:|--:|--:|--:|""")
    for (side, order), samples in sorted(totals.items()):
        before, *costs, changes = zip(*samples)
        fields = [
            RELEASES[side],
            order,
            f"{len(data[side]['ids']):,}",
            f"{median(before):,}",
            *(f"{median(c) / 1e6:.2f}" for c in costs),
            str(sum(changes)),
        ]
        print("| " + " | ".join(fields) + " |")
    print(
        f"\nReliability gate {'failed' if differences else 'passed for the observed jobs'}."
    )
    for (i, side, order), worker, pos, name in differences:
        print(
            f"\nBlock {i + 1}, {side}, {order}, worker {worker}, case {pos + 1} differed on `{name}`."
        )
    for job in jobs:
        events = [t for r in job["runs"] for _, _, t in r["events"]]
        if events:
            print(
                f"\nFirst unexpected failure for {job['cell']} at {min(events) / 1e6:.2f} ms."
            )
    return not differences


if __name__ == "__main__":
    jobs = (
        archive()
        if len(sys.argv) == 1
        else [json.loads(s) for s in Path(sys.argv[1]).read_text().splitlines()]
    )
    if not render(jobs):
        raise SystemExit(1)
