"""Specialize passing triples for one pinned pytest XML configuration."""

import os
import sys
from xml.etree import ElementTree as ET

import pytest
from _pytest import junitxml

from .plugin import data


class Passed:
    __slots__ = ("case",)

    def __init__(self, nodeid, duration):
        parts = junitxml.mangle_test_address(nodeid)
        self.case = ET.Element(
            "testcase",
            classname=".".join(parts[:-1]),
            name=junitxml.bin_xml_escape(parts[-1]),
            time=f"{duration:.3f}",
        )

    def to_xml(self):
        return self.case


class Fused(junitxml.LogXML):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.pending = []

    def drain(self):
        for report in self.pending:
            super().pytest_runtest_logreport(report)
        self.pending.clear()

    def pytest_runtest_logreport(self, report):
        key = (report.nodeid, None)
        if (
            report.passed
            and not report.user_properties
            and not hasattr(report, "wasxfail")
            and not hasattr(report, "node")
            and key not in self.node_reporters
            and report.when == ("setup", "call", "teardown")[len(self.pending)]
            and (not self.pending or self.pending[0].nodeid == report.nodeid)
        ):
            if report.when != "teardown":
                self.pending.append(report)
                return
            setup, call = self.pending
            self.node_reporters_ordered.append(
                Passed(report.nodeid, setup.duration + call.duration + report.duration)
            )
            self.pending.clear()
            self.add_stats("passed")
            data["junit"]["fused"] += 1
            return
        self.drain()
        super().pytest_runtest_logreport(report)

    def pytest_sessionfinish(self):
        self.drain()
        super().pytest_sessionfinish()


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    mode = os.environ["D153_XML"]
    if (
        sys.version_info[:3] != (3, 12, 16)
        or pytest.__version__ != "8.3.5"
        or config.option.xmlpath != "test-data.xml"
        or config.option.junitprefix
        or config.getini("junit_logging") != "no"
        or config.getini("junit_family") != "xunit2"
        or config.getini("junit_duration_report") != "total"
        or hasattr(config, "workerinput")
        or mode not in ("stock", "fused")
    ):
        raise RuntimeError("Unsupported JUnit configuration")
    data["junit"] = {"mode": mode, "fused": 0}
    if mode == "fused":
        original = junitxml.LogXML
        junitxml.LogXML = Fused
        config.add_cleanup(lambda: setattr(junitxml, "LogXML", original))


def pytest_sessionstart(session):
    xml = session.config.stash[junitxml.xml_key]
    if isinstance(xml, Fused) != (data["junit"]["mode"] == "fused"):
        raise RuntimeError("JUnit registration drift")
