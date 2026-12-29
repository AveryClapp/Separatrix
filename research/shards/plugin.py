"""Select D3 chunks after normal collection and record every pytest phase."""

import json
import os
import sys
from bisect import bisect_right
from pathlib import Path
from time import perf_counter_ns

import pytest

data = {"ids": [], "reports": [], "invalid": []}


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items):
    eligible = [
        t
        for t in items
        if not t.get_closest_marker("xfail")
        and not getattr(t.obj, "is_hypothesis_test", False)
    ]
    data["ids"] = [t.nodeid for t in eligible]
    if "D21_ORDER" in os.environ:
        order = json.loads(os.environ["D21_ORDER"])
        items[:] = eligible if order is None else [eligible[i] for i in order]
        return
    selected = set(json.loads(os.environ["CHUNKS"]))
    ends = json.loads(os.environ.get("D19_ENDS", "null"))

    def chunk(i):
        return (
            bisect_right(ends, i)
            if ends
            else int(os.environ["PARTS"]) * i // len(eligible)
        )

    items[:] = [t for i, t in enumerate(eligible) if chunk(i) in selected]


def pytest_runtest_logreport(report):
    if report.failed and report.when == "call":
        data.setdefault("failure_ns", perf_counter_ns())
    data["reports"].append(
        [report.nodeid, report.when, report.outcome, round(report.duration * 1e6)]
    )


def pytest_sessionfinish(session, exitstatus):
    if os.environ["EXPECTED_MODULE"] not in {
        getattr(m, "__file__", None) for m in list(sys.modules.values())
    }:
        data["invalid"].append("module drift")
    Path(os.environ["REPORT"]).write_text(json.dumps(data))
