"""D18. Prior-revision calibration and five-project complete test replay."""

import json
import platform
import subprocess
import sys
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from .replay import CASES, HISTORY, ROOT, WORK, profile, trial

TARGET = "a49d0c5db3087f8788b0c0c9cf11769e1240850d"
PRIOR = "dee080e17b6f9130c3e381f49578caa258e08a36"
METHODS = ("whole", "lpt", "exact", "hybrid")
SUITES = dict(
    CASES, more={"test": "tests/test_more.py", "module": "more_itertools/more.py"}
)


def prepare():
    repo = ROOT / "build/upstream/more-itertools"
    if not repo.exists():
        subprocess.run(
            [
                "git",
                "clone",
                "--no-checkout",
                "https://github.com/more-itertools/more-itertools.git",
                repo,
            ],
            check=True,
        )

    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args])

    if git("rev-parse", TARGET + "^1").decode().strip() != PRIOR:
        raise ValueError("Unexpected ancestry")
    for version, commit in (("good", PRIOR), ("fixed", TARGET)):
        root = WORK / "more" / version
        for file in (
            "more_itertools/more.py",
            "more_itertools/recipes.py",
            "more_itertools/__init__.py",
            "tests/__init__.py",
            "tests/test_more.py",
        ):
            path = root / file if file.startswith("tests/") else root / "src" / file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(
                git(
                    "show",
                    (TARGET if file.startswith("tests/") else commit) + ":" + file,
                )
            )


def measure():
    prepare()
    cases = json.loads((HISTORY / "results.json").read_text())["cases"]
    rng = Random(2043)
    rows = []
    with TemporaryDirectory(dir=WORK) as tmp:
        directory = Path(tmp)
        ids, samples, spec = profile(directory, cases, SUITES)
        for block in range(7):
            methods = list(METHODS)
            rng.shuffle(methods)
            runs = {
                p: trial(directory, spec, "fixed", p, ids, cases, SUITES)
                for p in methods
            }
            rows.append({"version": "fixed", "block": block, "runs": runs})
            print(block, flush=True)
    return {
        "python": platform.python_version(),
        "system": platform.system(),
        "machine": platform.machine(),
        "samples": samples,
        "spec": spec,
        "rows": rows,
    }


if __name__ == "__main__":
    data = measure()
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, indent=2)
        out.write("\n")
