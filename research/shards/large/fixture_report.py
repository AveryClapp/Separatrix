"""D119–120. Check dependency signals against installed wheel and observed failures."""

import sys
import sysconfig
from importlib.metadata import version
from pathlib import Path

from . import fixture_signal, literal_report, stream
from .dependency import PINS
from .literal import PANELS, rank


def check_files(root, panel, row):
    names = fixture_signal.fixtures((root / "conftest.py").read_bytes(), "dateutil")
    if row["fixture"]["fixtures"] != names:
        raise ValueError("Fixture name drift")
    pattern = fixture_signal.pattern(names)
    direct = []
    expanded = []
    for f in panel[1]:
        content = (root / f).read_bytes()
        if len(content) != row["bytes_first"]["sizes"][f]:
            raise ValueError("File size drift")
        if b"dateutil" in content:
            direct.append(f)
            expanded.append(f)
        elif pattern and pattern.search(content):
            expanded.append(f)
    if direct != row["literal"]["matches"] or expanded != row["fixture"]["matches"]:
        raise ValueError("Dependency signal drift")


def render(*, wheel=False):
    if wheel and any(version(p) != v for p, v in PINS.items()):
        raise ValueError("Wheel drift")
    print("""# D119–120 · how much failure coverage did ranking change?

Exploratory replay of D117–118 and D120. Count target files and test IDs
with a failed call or setup error. The first three files are each
assigned to one worker before live claims. Counts describe potential
exposure before accounting for within-file order or run time.
Ranking uses no failure labels. The last two columns count affected
files and affected IDs in the first three files.

| Suite | Signal | Matches | Affected among matches | First files | First IDs |
|:--|:--|--:|--:|--:|--:|""")
    for project, (panel, _) in PANELS.items():
        data = literal_report.archive(project, True)
        source, failed, errors = literal_report.verify(data, project, True)
        row = data["rows"][0]
        if wheel:
            check_files(Path(sysconfig.get_path("platlib")) / panel[0], panel, row)
        files = stream.order(panel, row["fixture"]["features"], "stream_bytes")
        bad = [n.split("::")[0] for n in failed | errors]
        affected = set(bad)
        hint = {n.split("::")[0] for n in source["ids"] if "dateutil" in n}
        for m in ("local", "literal", "fixture", "hint"):
            matches = hint if m == "hint" else [] if m == "local" else row[m]["matches"]
            first = set(rank(files, matches)[:3])
            print(
                f"| {project} | {m} | {len(matches)} | {len(affected.intersection(matches))} | {len(affected & first)}/{len(affected)} | {sum(f in first for f in bad)}/{len(bad)} |"
            )


if __name__ == "__main__":
    render(wheel=sys.argv[1:] == ["--wheel"])
