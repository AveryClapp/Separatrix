"""D158. Check initial reservations and measure the cost of ordering constraints."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from . import learn, live
from .anchor_order import RESERVED
from .transfer_cache import design
from .transfer_report import HERE, process_table, timing_table, verify
from .unicode_study import FOCAL


def archive():
    with gzip.open(HERE / "anchor_mixed.json.gz", "rt") as f:
        return json.load(f)


def render(result):
    number, _, arms = design("mixed", False, instrument="anchor")
    data = verify(result, "mixed", instrument="anchor")
    ids = data["target"]["ids"]
    positions = [ids.index(FOCAL + f"[{kind}]") for kind in ("index", "series")]
    group = [i for i, n in enumerate(ids) if n.split("::", 1)[0] == RESERVED]
    rows = result["rows"]
    times = timing_table(
        result,
        data,
        "mixed",
        number,
        arms,
        "reservation",
        "All arms use the directory cutoff and upstream reporting.",
    )
    splits = changes = wins_on_change = 0
    for block, row in enumerate(rows):
        profile = learn.summary(
            data["source"]["ids"], live.STUDIES["mixed"][0], row["observed"]["job"]
        )
        front = live.dispatch(profile, "front")
        anchor = live.dispatch(profile, "anchor")
        splits += anchor[1]
        if anchor != front:
            changes += 1
            wins_on_change += (
                times["anchor_stock"][0][block] < times["front_stock"][0][block]
            )
    print(
        f"\nAnchor striped the leader in {splits}/7 blocks and differed from front before live claims in {changes}/7. Exploratory count of anchor target wins over front on changed plans was {wins_on_change}."
    )
    print("""
Number of cases before each focal test on its worker. Across
seven blocks, show medians and the maximum prior case count.
Prior files is the maximum distinct other files seen before either
case. Hybrid can put the two cases on separate workers.

| Arm | Index | Series | Maximum | Prior files |
|:--|--:|--:|--:|--:|""")
    for arm in arms:
        before = []
        files = []
        for row in rows:
            shards = row["targets"][arm]["job"]["shards"]
            if arm in ("front_stock", "anchor_stock") and not any(
                s[: len(group)] == group for s in shards
            ):
                raise ValueError("Reserved file moved")
            counts = []
            for i in positions:
                shard = next(s for s in shards if i in s)
                n = shard.index(i)
                counts.append(n)
                files.append(
                    len({ids[j].split("::", 1)[0] for j in shard[:n]} - {RESERVED})
                )
            before.append(counts)
        a, b = map(median, zip(*before))
        print(f"| {arm} | {a:,} | {b:,} | {max(map(max, before)):,} | {max(files)} |")
    print("""
Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|""")
    hybrid, single, front, anchor = arms
    for a, b in [
        (anchor, hybrid),
        (anchor, single),
        (anchor, front),
        (front, single),
        (single, hybrid),
    ]:
        cells = []
        for candidate, control in zip(times[a], times[b]):
            wins, gain, _, _ = live.compare(control, candidate)
            cells.append(f"{gain:.2%} ({wins})")
        print(f"| {a} | {b} | " + " | ".join(cells) + " |")

    def passes(b, threshold):
        wins, gain, _, _ = live.compare(times[b][0], times[anchor][0])
        return wins >= 4 and gain >= threshold

    passed = (
        passes(hybrid, 0.05)
        and passes(front, 0.02)
        and live.compare(times[single][0], times[anchor][0])[1] >= -0.02
    )
    print(f"\nAnchor criterion {'met' if passed else 'missed'}.")
    process_table(rows, arms)


if __name__ == "__main__":
    render(
        archive() if len(sys.argv) == 1 else json.loads(Path(sys.argv[1]).read_bytes())
    )
