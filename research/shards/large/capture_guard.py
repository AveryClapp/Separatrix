"""D148–152. Pinned global descriptor snapshots and capture evidence."""

import os
import stat
import sys


def guarded(stream, counts):
    original = stream.snap
    file = stream.tmpfile

    def snap():
        stream._assert_state("snap", ("started", "suspended"))
        file.seek(0)
        if os.fstat(file.fileno()).st_size == 0:
            counts[0] += 1
            return ""
        counts[1] += 1
        return original()

    return snap


def pytest_sessionstart(session):
    import pytest
    from _pytest.capture import FDCapture

    from .plugin import data

    if sys.version_info[:3] != (3, 12, 16) or pytest.__version__ != "8.3.5":
        raise RuntimeError("Unsupported capture environment")
    manager = session.config.pluginmanager.getplugin("capturemanager")
    capture = manager._global_capturing
    mode = os.environ["D148_CAPTURE"]
    evidence = data["capture_guard"] = {"mode": mode, "sections": []}
    for stream in (capture.out, capture.err):
        if (
            type(stream) is not FDCapture
            or "snap" in vars(stream)
            or not stat.S_ISREG(os.fstat(stream.tmpfile.fileno()).st_mode)
        ):
            raise RuntimeError("Expected global regular-file capture")
        if mode == "guard":
            stream.snap = guarded(stream, evidence.setdefault("counts", [0, 0]))
            session.config.add_cleanup(lambda s=stream: delattr(s, "snap"))
        elif mode != "stock":
            raise RuntimeError("Unexpected capture mode")


def pytest_runtest_logreport(report):
    from .plugin import data

    for title, body in report.sections:
        if body and title in (
            f"Captured stdout {report.when}",
            f"Captured stderr {report.when}",
        ):
            data["capture_guard"]["sections"].append([report.nodeid, title])


def audit(row, ids):
    reference = None
    for arm, item in row.items():
        mode = arm.split("_")[1]
        sections = []
        job = item["job"]
        for shard, run in zip(job["shards"], job["runs"]):
            obs = run["capture_guard"]
            if obs["mode"] != mode or mode not in ("stock", "guard"):
                raise ValueError("Capture mode drift")
            if mode == "guard":
                counts = obs["counts"]
                if (
                    len(counts) != 2
                    or any(type(v) is not int or v < 0 for v in counts)
                    or sum(counts) < 4 * len(shard)
                ):
                    raise ValueError("Invalid snapshot counts")
            elif "counts" in obs:
                raise ValueError("Patched control")
            if obs["sections"]:
                nodes = {ids[i] for i in shard}
                for node, title in obs["sections"]:
                    if node not in nodes or title not in {
                        f"Captured {s} {p}"
                        for s in ("stdout", "stderr")
                        for p in ("setup", "call", "teardown")
                    }:
                        raise ValueError("Invalid captured section")
                sections.extend(obs["sections"])
        sections.sort()
        if reference is not None and sections != reference:
            raise ValueError("Captured section drift")
        reference = sections
