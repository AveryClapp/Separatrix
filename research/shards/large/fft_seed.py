"""D25R. Keep the legacy NumPy stream independent of shard assignment."""

from zlib import crc32

import numpy as np
import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    np.random.seed(crc32(item.nodeid.encode("utf-8")))
