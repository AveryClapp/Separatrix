"""Run a sequence of single-file pytest collections in one worker."""

import json
from time import perf_counter_ns as clock

import pytest

from .plugin import data, path
from .queue_runner import claim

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
    data.update(plan_ns=0, collect_ns=[], claims=[], shards=[[], [], []])
    shard = data["shards"][worker]

    rule = order.get("pilot")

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
        offset = len(data["ids"])
        data["ids"].extend(item.nodeid for item in items)
        selection = (
            range(worker, len(items), 3) if index < shared else range(len(items))
        )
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

    if rule:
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
        if shared:
            run_file(0)
        run_file(shared + worker)
    first = 3 if rule else shared + 3
    with open(order["stream"], "ab", buffering=0) as log:
        while True:
            start = clock()
            index = claim(log, worker, len(files) - first)
            data["plan_ns"] += clock() - start
            if index >= len(files) - first:
                break
            data["claims"].append(index)
            run_file(index + first)
    session.testscollected = len(shard)
    return True
