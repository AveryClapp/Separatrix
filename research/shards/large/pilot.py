"""D84–86. Replicate a large file only after seeing its expansion."""

from pathlib import Path
from time import monotonic, sleep

RATES = {"pilot": 32, "eager": 128}
STUDIES = {
    "pilot_giant": ("stripe", 2108),
    "pilot_window": ("transfer", 2109),
    "pilot_array": (None, 2110),
    "pilot_scipy": ("flow", 2111),
    "pilot_stress": (None, 2112),
}
METHODS = [
    "cyclic",
    "median",
    "lpt_one",
    "adaptive",
    "stream_bytes",
    "stream_bytes_top",
    "eager",
    "pilot",
]


def split(count, rule):
    rate, size = rule
    if type(count) is not int or count <= 0 or rate not in RATES.values() or size <= 0:
        raise ValueError("Invalid pilot inputs")
    return 3 * rate * count > size


def publish(log, count):
    target = Path(log + ".count")
    tmp = target.with_suffix(".pending")
    tmp.write_text(str(count))
    tmp.replace(target)


def receive(log):
    target = Path(log + ".count")
    deadline = monotonic() + 30
    while not target.exists():
        if monotonic() >= deadline:
            raise TimeoutError("Missing pilot collection")
        sleep(0.001)
    return int(target.read_text())
