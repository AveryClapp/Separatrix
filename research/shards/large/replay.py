"""D42. Compare history-free and robust placement on the D33 failures."""

import json
import sys
import sysconfig
from pathlib import Path
from tempfile import TemporaryDirectory

from .dependency import METHODS as ORIGINAL
from .dependency import PANEL, ROOT, measure, routed_trial
from .pool import placement
from .series import size_route

METHODS = [*ORIGINAL, "robust", "robust_first", "bytes", "bytes_first"]


def extra(base, profiles, ref, method, priority):
    sizes = {}

    def by_size(_):
        package = Path(sysconfig.get_path("platlib")) / PANEL[0]
        sizes.update({f: (package / f).stat().st_size for f in PANEL[1]})
        return size_route(sizes, PANEL)

    cold = method.startswith("bytes")
    result = routed_trial(
        base,
        None if cold else profiles,
        ref,
        "static",
        panel=PANEL,
        router=by_size if cold else placement,
        priority=priority,
        feedback=True,
    )
    if cold:
        result["sizes"] = sizes
    return result


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        data = measure(Path(tmp), methods=METHODS, seed=2067, extra=extra)
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, separators=(",", ":"))
        out.write("\n")
