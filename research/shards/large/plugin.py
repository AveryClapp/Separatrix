"""Preserve the upstream selection and record each selected test phase."""

import json
import os
import sys
from pathlib import Path
from time import perf_counter_ns

import pytest

path = Path(os.environ["D22_REPORT"])
data = {"ids": [], "reports": []}


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items):
    if data.get("stream"):
        return
    data["ids"] = [t.nodeid for t in items]
    order = json.loads(path.read_text())
    if isinstance(order, dict):
        start = perf_counter_ns()
        from .backend import planner

        source = (
            json.loads(Path(order["source"]).read_text()) if order["source"] else None
        )
        if "queue" in order:
            from .dispatch import batches, partition

            if "shared" in order:
                data["private"], data["batches"] = partition(
                    source, data["ids"], order["shared"]
                )
                private_priority = order.get("private_priority")
                if private_priority:
                    data["private"].sort(
                        key=lambda i: private_priority not in data["ids"][i]
                    )
            else:
                data["batches"] = batches(source, data["ids"], order["method"])
            data["queue_order"] = order
            data["plan_ns"] = perf_counter_ns() - start
            return
        if "routes" in order:
            from .route import local_plan

            data["shards"] = local_plan(
                source, data["ids"], order["method"], order["routes"]
            )
        else:
            data["shards"] = planner(source, data["ids"], order["method"])
        priority = order.get("priority")
        order = data["shards"][order["worker"]]
        if priority:
            order = sorted(order, key=lambda i: priority not in data["ids"][i])
        data["plan_ns"] = perf_counter_ns() - start
    if order is not None:
        items[:] = [items[i] for i in order]


@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    if "queue_order" in data:
        from .queue_runner import run

        if session.testsfailed or session.config.option.collectonly:
            raise session.Interrupted("Queue requires a successful collection")
        return run(session, data.pop("queue_order"), data)
    return None


def pytest_runtest_logreport(report):
    if report.failed and report.when == "call":
        data.setdefault("failures", []).append([report.nodeid, perf_counter_ns()])
    if report.failed and report.when == "setup":
        data.setdefault("setup_failures", []).append([report.nodeid, perf_counter_ns()])
    data["reports"].append(
        [
            report.nodeid,
            report.when,
            report.outcome,
            hasattr(report, "wasxfail"),
            round(report.duration * 1e6),
        ]
    )


def pytest_sessionfinish():
    if sys.pycache_prefix:
        data["bytecode"] = [sys.pycache_prefix, not sys.dont_write_bytecode]
    path.write_text(json.dumps(data))
