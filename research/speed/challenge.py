"""Compare arbitrary local commands against an explicit, deterministic verdict contract."""
import json
from pathlib import Path
from random import Random
from statistics import median
import subprocess
import sys
from time import perf_counter_ns as clock

from .report import TARGET


def timed(argv, expected, root):
    if not isinstance(argv, list) or not argv or not all(isinstance(x, str) for x in argv):
        raise ValueError("Use a nonempty argument vector")
    start = clock()
    proc = subprocess.run(argv, cwd=root, capture_output=True, timeout=1800)
    duration = clock() - start
    if (proc.returncode != expected["exit"] or proc.stdout != expected["stdout"].encode()
            or proc.stderr != expected.get("stderr", "").encode()):
        raise ValueError(f"Unexpected exit or output for {argv[0]}")
    return duration


def compare(cases, root):
    if not isinstance(cases, dict) or not cases:
        raise ValueError("Supply at least one named case")
    rng = Random(2027)
    results = {}
    for name, case in cases.items():
        expected = case["expected"]
        if expected["exit"] not in (0, 1) or not expected["stdout"].strip():
            raise ValueError("Require a 0/1 exit and a nonempty stable verdict")
        samples = []
        for _ in range(5):
            methods = ["baseline", "candidate"]
            rng.shuffle(methods)
            samples.append({m: timed(case[m], expected, root) for m in methods})
        ratio = median(s["baseline"] / s["candidate"] for s in samples)
        results[name] = {"ns": samples, "speedup": ratio, "met": ratio >= TARGET}
    return results


if __name__ == "__main__":
    path = Path(sys.argv[1]).resolve()
    report = compare(json.loads(path.read_text()), path.parent)
    print(json.dumps(report, indent=2))
    if not all(r["met"] for r in report.values()):
        raise SystemExit(2)
