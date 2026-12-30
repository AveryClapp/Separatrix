"""Differential checks on pinned pytest before running D148–152."""

import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from .run import ROOT

PROBE = r"""
import os
import sys
import pytest


@pytest.fixture
def setup():
    print("setup")
    yield
    os.write(2,b"teardown\n")


def test_output(setup):
    print("python")
    os.write(1,b"native\n")
    os.write(2,b"bad-\xff\n")
    assert False


def test_fixture(capfd):
    print("text")
    os.write(2,b"native\n")
    assert capfd.readouterr()==("text\n","native\n")
    assert capfd.readouterr()==("","")


def test_silent():
    pass
"""


def check():
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        folder = Path(tmp)
        report = folder / "report.json"
        (folder / "test_output.py").write_text(PROBE)
        outputs = []
        for mode in ("stock", "guard"):
            report.write_text("null")
            env = dict(
                os.environ,
                PYTHONPATH=str(ROOT),
                PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                PYTEST_ADDOPTS="",
                D22_REPORT=str(report),
                D148_CAPTURE=mode,
            )
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "-q",
                    "--tb=short",
                    "-p",
                    "research.shards.large.plugin",
                    "-p",
                    "research.shards.large.capture_guard",
                ],
                check=False,
                cwd=folder,
                env=env,
                capture_output=True,
                timeout=30,
            )
            if proc.returncode != 1 or b"1 failed, 2 passed" not in proc.stdout:
                raise RuntimeError(proc.stdout[-1000:], proc.stderr[-1000:])
            section = proc.stdout.split(b"Captured stdout setup", 1)[1].split(
                b"short test summary", 1
            )[0]
            if not all(
                value in section
                for value in (
                    b"setup\n",
                    b"python\nnative\n",
                    "bad-�\n".encode(),
                    b"teardown\n",
                )
            ):
                raise ValueError("Missing captured output")
            data = json.loads(report.read_bytes())
            outputs.append(
                (
                    section,
                    data["capture_guard"]["sections"],
                    [r[:4] for r in data["reports"]],
                )
            )
        if outputs[0] != outputs[1] or min(data["capture_guard"]["counts"]) < 1:
            raise ValueError("Capture probe mismatch")


if __name__ == "__main__":
    check()
