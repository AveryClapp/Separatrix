"""D12. Use the same single older-release timing log for both informed schedulers."""
import json
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

from .order import build
from .run import HERE, PROJECTS, WORK, prepare, sources

METHODS = ("ninja", "informed", "longest")


def measure():
    rng = Random(2035)
    rows = []
    prior = json.loads((HERE/"prior.json").read_text())
    old = json.loads((HERE/"results.json").read_text())["rows"]
    for name, spec in PROJECTS.items():
        target, training = sources(name), sources(name, prior[name])
        expected = next((r["binary"], r["stdout"]) for r in old
                        if r["project"]==name and r["step"]=="cold")
        for block in range(7):
            with TemporaryDirectory(dir=WORK) as tmp:
                root = Path(tmp)
                prepare(root, training, Path(spec[3]).name, "cold", "ninja")
                if name == "zlib" and sys.platform == "darwin":
                    # zlib 1.3 checks for a macro before defining a legacy fallback.
                    graph = root/"build.ninja"
                    graph.write_text(graph.read_text().replace(" -O2 ", " -O2 -Dfdopen=fdopen "))
                calibration, _ = build(root, name, "ninja", None)
                log = (root/".ninja_log").read_bytes()
            methods = list(METHODS)
            rng.shuffle(methods)
            runs = {}
            for method in methods:
                with TemporaryDirectory(dir=WORK) as tmp:
                    root = Path(tmp)
                    prepare(root, target, Path(spec[3]).name, "cold", "ninja")
                    if method != "ninja":
                        (root/".ninja_log").write_bytes(log)
                    runs[method], evidence = build(root, name, method, None)
                    if evidence != expected:
                        raise ValueError("Output mismatch")
            rows.append(dict(project=name, block=block, calibration=calibration,
                             digests=expected, runs=runs))
            print(name, block, flush=True)
    return rows


if __name__ == "__main__":
    data = measure()
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, indent=2)
        out.write("\n")
