"""Select D3 chunks after normal collection and record every pytest phase."""
import json
import os
from pathlib import Path
import sys

import pytest

data = dict(ids=[], reports=[], invalid=[])


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items):
    eligible = [t for t in items if not t.get_closest_marker("xfail")
                and not getattr(t.obj, "is_hypothesis_test", False)]
    data["ids"] = [t.nodeid for t in eligible]
    selected = set(json.loads(os.environ["CHUNKS"]))
    items[:] = [t for i,t in enumerate(eligible) if int(os.environ["PARTS"])*i//len(eligible) in selected]


def pytest_runtest_logreport(report):
    data["reports"].append([report.nodeid, report.when, report.outcome, round(report.duration*1e6)])


def pytest_sessionfinish(session, exitstatus):
    if os.environ["EXPECTED_MODULE"] not in {getattr(m, "__file__", None) for m in list(sys.modules.values())}:
        data["invalid"].append("module drift")
    Path(os.environ["REPORT"]).write_text(json.dumps(data))
