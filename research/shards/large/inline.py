"""D25. Plan from each live worker's own collection and cross-check assignments."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from .backend import planner
from .forward import ROOT, SOURCE, TARGET, calibrate, execute, trial

PANEL = ("scipy", ["fft/tests/test_basic.py", "fft/tests/test_real_transforms.py"])
METHODS = ["standalone", "hybrid", "matched", "scenario"]


def agree(runs, n):
    plans = [r.pop("shards") for r in runs]
    shards = plans[0]
    if (
        len(shards) != 3
        or any(p != shards for p in plans)
        or sorted(i for s in shards for i in s) != list(range(n))
    ):
        raise ValueError("Worker disagreement or incomplete coverage")
    return shards


def inline_trial(base, source, ref, method):
    start = clock()
    path = base / "profiles.json"
    path.write_text(json.dumps({k: source[k] for k in ("ids", "samples")}))
    published = clock()

    def worker(i):
        return execute(
            base,
            PANEL,
            reference=ref,
            inline={"source": str(path), "method": method, "worker": i},
        )

    with ThreadPoolExecutor(max_workers=3) as pool:
        runs = list(pool.map(worker, range(3)))
    shards = agree(runs, len(ref["ids"]))
    return {
        "publish_ns": published - start,
        "shards": shards,
        "runs": runs,
        "wall_ns": clock() - start,
    }


def measure(base, source):
    start = clock()
    oracle = execute(base, PANEL)
    elapsed = clock() - start
    ref = {"ids": oracle.pop("ids"), "outcomes": oracle.pop("outcomes")}
    print(len(ref["ids"]), elapsed / 1e9, flush=True)
    rows = []
    rng = Random(2050)
    for i in range(7):
        methods = METHODS.copy()
        rng.shuffle(methods)
        row = {}
        for m in methods:
            row[m] = (
                trial(base, PANEL, source, ref, "matched", planner)
                if m == "standalone"
                else inline_trial(base, source, ref, m)
            )
        rows.append(row)
        print(i, flush=True)
    return {**ref, "oracle": oracle, "oracle_ns": elapsed, "rows": rows}


def main(folder):
    packages = {p: version(p) for p in SOURCE}
    folder.mkdir(exist_ok=True)
    path = folder / "source.json"
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        if packages == SOURCE:
            result = calibrate(Path(tmp), PANEL)
            print(len(result["ids"]), result["calibration_ns"] / 1e9, flush=True)
        elif packages == TARGET:
            result = measure(Path(tmp), json.loads(path.read_text()))
            path = folder / "target.json"
        else:
            raise ValueError("Version drift")
    with path.open("x") as out:
        json.dump({"packages": packages, **result}, out, separators=(",", ":"))
        out.write("\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
