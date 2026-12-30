"""Transmit the first failed call and setup without interrupting pytest."""

import json
import os
import socket

import pytest

from .plugin import data


def pytest_configure(config):
    global channel
    channel = socket.socket(fileno=int(os.environ.pop("D159_FD")))
    channel.set_inheritable(False)
    config.add_cleanup(channel.close)


@pytest.hookimpl(trylast=True)
def pytest_runtest_logreport(report):
    if not report.failed or report.when not in ("setup", "call"):
        return
    ledger = data["failures" if report.when == "call" else "setup_failures"]
    if len(ledger) == 1:
        node, stamp = ledger[0]
        if report.nodeid != node:
            raise RuntimeError("Failure event mismatch")
        channel.send(json.dumps([node, report.when, stamp]).encode())
