"""Overlap validation and atomic publication with independent test workers."""

import json
import sysconfig
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter_ns as clock

from . import bytecode_study as study
from . import directory, import_cache, timely


def order(entries, prefix, site):
    old = import_cache.roots(site)

    def timestamp(name):
        label, rel = name.split("/", 1)
        return import_cache.cached(prefix, old[label] / rel).stat().st_mtime_ns, name

    return sorted(entries, key=timestamp)


TAILS = ("half", "quorum", "all")
BACKGROUND = ("early", "lexical", *TAILS, *timely.METHODS)


def deadline_plan(entries, rule, prior):
    return timely.schedule(entries, prior, select(entries, "quorum", prior), rule)


def select(entries, rule, prior):
    if rule in timely.METHODS:
        return deadline_plan(entries, rule, prior)[0]
    selected = import_cache.choose(entries, "compact")
    if rule == "lexical":
        return selected
    if rule not in ("early", *TAILS) or sorted(prior) != sorted(entries):
        raise ValueError("Invalid import order")
    admitted = set(selected)
    core = [name for name in prior if name in admitted]
    if rule == "early":
        return core
    for name in prior:
        if name in admitted:
            continue
        size, _, mask = entries[name]
        factor = 2 if rule == "half" else max(0, import_cache.POPCOUNT[mask] - 1)
        if rule == "all" or size * factor > import_cache.CUTOFF:
            core.append(name)
    return core


def trial(
    folder, panel, ref, feedback, policy, rule, prefix, old_site, *, notify=False
):
    start = clock()
    entries = json.loads((folder / "manifest.json").read_bytes())
    prior = (
        json.loads((folder / "order.json").read_bytes()) if rule != "lexical" else None
    )
    if rule in timely.METHODS:
        selected, boundary = deadline_plan(entries, rule, prior)
    else:
        selected = select(entries, rule, prior)
    collisions = []
    old = import_cache.roots(old_site)
    new = import_cache.roots(Path(sysconfig.get_path("platlib")))

    def fill():
        begin = clock()
        batches = [selected]
        if rule in timely.METHODS:
            batches = timely.batches(selected, boundary)
        elif rule in TAILS:
            n = len(import_cache.choose(entries, "compact"))
            batches = [selected[:n], selected[n:]]
        linked = []
        for batch in batches:
            linked.extend(
                directory.restore(
                    batch, old, new, folder / "cache", prefix, collisions=collisions
                )
            )
        return linked, clock() - begin

    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(fill)
        launch = clock() - start
        run = study.job(
            folder,
            panel,
            ref,
            feedback,
            policy,
            ("switch", prefix),
            count_cache=False,
            notify=notify,
        )
        linked, duration = future.result()
    elapsed = clock() - start
    restore = elapsed - run["load_ns"] - run["job"]["wall_ns"]
    return {
        **run,
        "cache": study.footprint(prefix),
        "linked": linked,
        "collisions": collisions,
        "launch_ns": launch,
        "restore_ns": restore,
        "background_ns": duration,
        "elapsed_ns": elapsed,
    }


def audit(item, selected, eligible):
    linked = item["linked"]
    collisions = item["collisions"]
    missed = set(collisions)
    expected = [n for n in selected if n in eligible]
    if (
        not missed.issubset(expected)
        or len(missed) != len(collisions)
        or linked != [n for n in expected if n not in missed]
        or item["cache"][0] < len(expected)
    ):
        raise ValueError("Prefetch admission drift")
    elapsed = item["elapsed_ns"]
    duration = item["background_ns"]
    launch = item["launch_ns"]
    if (
        any(type(v) is not int or v <= 0 for v in (duration, launch, elapsed))
        or duration > elapsed
        or launch > item["restore_ns"]
        or elapsed != item["restore_ns"] + item["load_ns"] + item["job"]["wall_ns"]
    ):
        raise ValueError("Background timing drift")
