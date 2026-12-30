"""D157. Fixed file sequences with the streaming runner's fixture boundaries."""

import json
from time import perf_counter_ns as clock

import pytest

from .plugin import data, path

plan = json.loads(path.read_bytes())
data.update(stream=True, collect_ns=[], events=[])


@pytest.hookimpl(tryfirst=True)
def pytest_collection(session):
    return True


def pytest_runtest_logreport(report):
    if report.failed:
        data["events"].append([report.nodeid, report.when, clock()])


@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    count = 0
    for filename, indices in plan:
        start = clock()
        prior = session.testsfailed
        items = session.perform_collect([filename])
        data["collect_ns"].append(clock() - start)
        if session.testsfailed != prior or not items:
            raise session.Interrupted("Incomplete replay collection")
        data["ids"].extend(i.nodeid for i in items)
        selected = [items[i] for i in indices]
        for i, item in enumerate(selected):
            following = selected[i + 1] if i + 1 < len(selected) else None
            item.ihook.pytest_runtest_protocol(item=item, nextitem=following)
            if session.shouldfail or session.shouldstop:
                raise session.Interrupted("Interrupted worker history")
        count += len(selected)
    session.testscollected = count
    return True
