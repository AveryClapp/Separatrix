"""D38. Replay the frozen D36 policies on scikit-learn wheels."""

import json
import sys
from functools import partial
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from .replica import METHODS, ROOT, measure, run_job
from .run import SKLEARN_PANEL as PANEL

SOURCE = {
    "scikit-learn": "1.7.1",
    "numpy": "2.2.5",
    "scipy": "1.15.2",
    "joblib": "1.5.2",
    "threadpoolctl": "3.6.0",
}
TARGET = {**SOURCE, "scikit-learn": "1.7.2"}


def main(
    folder,
    *,
    panel=PANEL,
    methods=METHODS,
    seed=2063,
    job=run_job,
    old=SOURCE,
    new=TARGET,
    include_phases=False,
):
    packages = {p: version(p) for p in old}
    if packages not in (old, new):
        raise ValueError("Environment drift")
    folder.mkdir(exist_ok=True)
    path = folder / ("source.json" if packages == old else "target.json")
    if path.exists():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        data = measure(
            Path(tmp),
            None if packages == old else folder / "source.json",
            panel=panel,
            methods=methods,
            seed=seed,
            run_job=partial(job, panel=panel),
            include_phases=include_phases,
        )
    with path.open("x") as f:
        json.dump({"packages": packages, **data}, f, separators=(",", ":"))
        f.write("\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
