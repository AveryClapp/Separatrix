"""Screen file omissions for disagreement without using target timings."""

from collections import Counter

from . import learn, live
from .elastic_report import PANELS, archive
from .transfer_report import verify


def screen(profiles):
    if len(profiles) != 7:
        raise ValueError("Incomplete scouts")
    counts = {f: row[0] for f, row in profiles[0].items()}
    if len(counts) < 5 or any(
        {f: row[0] for f, row in p.items()} != counts for p in profiles
    ):
        raise ValueError("Source membership drift")
    total = sum(counts.values())
    for omitted, count in counts.items():
        decisions = []
        for profile in profiles:
            reduced = {f: v for f, v in profile.items() if f != omitted}
            fixed = {f: [n, 50 * n, *rest] for f, (n, _, *rest) in reduced.items()}
            files, width = live.dispatch(reduced, "elastic")
            order, point = live.dispatch(fixed, "elastic")
            if order != files:
                raise ValueError("Order drift")
            decisions.append((width, point))
        yield omitted, total - count, decisions


def render():
    print("""# D166 · source width disagreements

Each column counts one-file omissions by number of scouts with
different width decisions out of seven. Rows can overlap.

| Panel | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|""")
    eligible = []
    for project in PANELS:
        result = archive(project)
        data = verify(result, project, instrument="elastic")
        profiles = [
            learn.summary(
                data["source"]["ids"], live.STUDIES[project][0], r["observed"]["job"]
            )
            for r in result["rows"]
        ]
        hist = Counter()
        for omitted, size, decisions in screen(profiles):
            changes = sum(x != y for x, y in decisions)
            hist[changes] += 1
            if changes >= 5:
                eligible.append((-size, project, omitted, decisions))
        print(f"| {project} | " + " | ".join(str(hist[i]) for i in range(8)) + " |")
    if eligible:
        size, project, omitted, decisions = min(eligible)
        print(
            f"\n{len(eligible)} eligible. Nominate {project} excluding `{omitted}` with {-size:,} source cases."
        )
        print(
            "\nMinimax / fixed widths in scout order are "
            + ", ".join(f"{a}/{b}" for a, b in decisions)
            + "."
        )
    else:
        print("\nNo subset reached five disagreements. No nomination.")


if __name__ == "__main__":
    render()
