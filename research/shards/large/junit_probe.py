"""Compare normalized XML from the pinned passing-triple reporter."""

import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from .run import ROOT

PROBE = r"""
import pytest


@pytest.mark.parametrize("v",[1,2],ids=["a&b", "a<z>"])
def test_pass(v):
    assert v


def test_property(record_property):
    record_property("mode","a&b")


@pytest.mark.xfail
def test_expected():
    assert False


def test_skip():
    pytest.skip("skipped")


def test_failure():
    assert False


@pytest.fixture
def broken():
    raise ValueError("setup")


def test_broken(broken):
    pass


@pytest.fixture
def after():
    yield
    raise ValueError("teardown")


def test_after(after):
    pass
"""


def check():
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        base = Path(tmp)
        (base / "test_sample.py").write_text(PROBE)
        outputs = []
        for mode in ("stock", "fused"):
            report = base / "report.json"
            report.write_text("null")
            xml = base / "test-data.xml"
            xml.unlink(missing_ok=True)
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "-q",
                    "--capture=no",
                    "--junitxml=test-data.xml",
                    "-p",
                    "research.shards.large.plugin",
                    "-p",
                    "research.shards.large.junit_fuse",
                ],
                env=dict(
                    os.environ,
                    PYTHONPATH=str(ROOT),
                    PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                    PYTEST_ADDOPTS="",
                    D22_REPORT=str(report),
                    D153_XML=mode,
                ),
                cwd=base,
                capture_output=True,
                timeout=30,
                check=False,
            )
            if proc.returncode != 1 or not xml.exists():
                raise RuntimeError(proc.stdout[-1000:], proc.stderr[-1000:])
            raw = json.loads(report.read_bytes())
            if raw["junit"]["fused"] != (2 if mode == "fused" else 0):
                raise ValueError("Unexpected fast path coverage")
            root = ET.parse(xml).getroot()
            for element in root.iter():
                for name in ("time", "timestamp"):
                    element.attrib.pop(name, None)
            outputs.append(ET.tostring(root))
        if outputs[0] != outputs[1]:
            raise ValueError("JUnit differential mismatch")


if __name__ == "__main__":
    check()
