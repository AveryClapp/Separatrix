"""Run a sequence of single-file pytest collections in one worker."""

import json
from time import perf_counter_ns as clock

import pytest

from .plugin import data, path
from .queue_runner import TailClaims, claim

order = json.loads(path.read_text())
data["stream"] = True


@pytest.hookimpl(tryfirst=True)
def pytest_collection(session):
    # Defer collection until each file is claimed.
    return True


@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    if session.testsfailed or session.config.option.collectonly:
        raise session.Interrupted("Streaming requires an executable session")
    worker = order["worker"]
    files = session.config.args
    shared = int(order["shared"])
    width = order.get("width", 0)
    data.update(plan_ns=0, collect_ns=[], claims=[], shards=[[], [], []])
    shard = data["shards"][worker]

    rule = order.get("pilot")
    probe = order.get("scout")
    if probe:
        from . import pilot, scout

        data["wait_ns"] = 0

    def run_file(index):
        nonlocal shared
        start = clock()
        failures = session.testsfailed
        items = session.perform_collect([files[index]])
        data["collect_ns"].append(clock() - start)
        if session.testsfailed != failures or not items:
            raise session.Interrupted("Incomplete file collection")
        start = clock()
        if rule and index == 0 and worker == 0:
            from .pilot import publish, split

            publish(order["stream"], len(items))
            data["pilot_count"] = len(items)
            data["wait_ns"] = 0
            shared = int(split(len(items), rule))
        if probe and index == worker:
            pilot.publish(scout.logs(order["stream"])[worker], len(items))
        offset = len(data["ids"])
        data["ids"].extend(item.nodeid for item in items)
        striped = (
            scout.split(len(items), probe) if probe and index < 3 else index < shared
        )
        if width and index == 0:
            selection = range(worker, len(items), width)
        else:
            selection = range(worker, len(items), 3) if striped else range(len(items))
        priority = order.get("file_priority")
        if priority:
            selection = sorted(selection, key=lambda i: priority not in items[i].nodeid)
        shard.extend(offset + i for i in selection)
        data["plan_ns"] += clock() - start
        for pos, i in enumerate(selection):
            following = items[selection[pos + 1]] if pos + 1 < len(selection) else None
            item = items[i]
            item.ihook.pytest_runtest_protocol(item=item, nextitem=following)
            if session.shouldfail:
                raise session.Failed(session.shouldfail)
            if session.shouldstop:
                raise session.Interrupted(session.shouldstop)

    bundle = order.get("bundle")
    if bundle:
        if worker == 0:
            for i in range(bundle):
                run_file(i)
        else:
            run_file(bundle + worker - 1)
    elif width:
        run_file(max(0, worker - width + 1))
    elif rule:
        run_file(worker)
        if worker:
            start = clock()
            from .pilot import receive, split

            count = receive(order["stream"])
            data["pilot_count"] = count
            shared = int(split(count, rule))
            data["wait_ns"] = clock() - start
            data["plan_ns"] += data["wait_ns"]
            if shared:
                run_file(0)
    else:
        if shared and not order.get("private_first"):
            run_file(0)
        run_file(shared + worker)
        if shared and order.get("private_first"):
            run_file(0)
    first = 4 - width if width else 3 if rule else shared + 3
    if bundle:
        first = bundle + 2

    def help_peers(block):
        start = clock()
        counts = scout.observe(order["stream"], block=block)
        if counts is not None:
            data["counts"] = counts
            data["transition"] = len(data["claims"])
        elapsed = clock() - start
        data["wait_ns"] += elapsed
        data["plan_ns"] += elapsed
        if counts is not None:
            for i, n in enumerate(counts):
                if i != worker and scout.split(n, probe):
                    run_file(i)

    tail = order.get("tail")
    cursor = TailClaims(len(files) - first, tail) if tail is not None else None
    with open(order["stream"], "a+b" if cursor else "ab", buffering=0) as log:
        while True:
            if probe and "counts" not in data:
                help_peers(False)
            start = clock()
            index = (
                cursor.claim(log, worker)
                if cursor
                else claim(log, worker, len(files) - first)
            )
            data["plan_ns"] += clock() - start
            if index >= len(files) - first:
                if probe and "counts" not in data:
                    help_peers(True)
                break
            data["claims"].append(index)
            run_file(index + first)
    session.testscollected = len(shard)
    return True
