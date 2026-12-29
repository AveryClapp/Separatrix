"""Check the D12 training and target schedules and calculate paired costs."""
from itertools import product
import json
from pathlib import Path
from random import Random
from statistics import median
import sys

from separatrix.scheduling import longest_first
from .run import HERE, PROJECTS
from .transfer import METHODS


def audit(rows):
    base = json.loads((HERE/"results.json").read_text())["rows"]
    if [(r["project"],r["block"]) for r in rows] != list(product(PROJECTS,range(7))):
        raise ValueError("Missing trial")
    rng = Random(2035)
    for row in rows:
        order = list(METHODS)
        rng.shuffle(order)
        reference = next(r for r in base if r["step"]=="cold" and r["project"]==row["project"])
        if row["digests"] != [reference["binary"], reference["stdout"]] or list(row["runs"]) != order:
            raise ValueError("Wrong evidence or order")
        prior = {k:t for k,(_,t) in row["calibration"]["actions"].items() if k.endswith(".o")}
        targets = set(reference["runs"]["ninja"]["actions_ms"])
        for trial in [row["calibration"],*row["runs"].values()]:
            if trial["wall"] != trial["test"]+trial["build"] or min(trial["test"],trial["build"]) <= 0:
                raise ValueError("Phase mismatch")
        for trial in row["runs"].values():
            if set(trial["actions"]) != targets:
                raise ValueError("Missing actions")
        expected = longest_first(targets-{"program"}, prior)+["program"]
        if list(row["runs"]["longest"]["actions"]) != expected:
            raise ValueError("Unexpected submission order")


def render(rows):
    audit(rows)
    print("# D12 · release-to-release scheduling")
    print("\nMedian paired ratios and ranges. Above one favors longest-first.")
    print("\n| Project | Fresh / longest | Informed / longest | Wins vs informed | Both charged prior | Fresh / charged longest |")
    print("|:--|--:|--:|--:|--:|--:|")
    for project in PROJECTS:
        group = [r for r in rows if r["project"]==project]
        def ratios(baseline, charge=False):
            values = []
            for r in group:
                fee = r["calibration"]["wall"] if charge else 0
                control = r["runs"][baseline]["wall"] + (fee if baseline=="informed" else 0)
                values.append(control/(r["runs"]["longest"]["wall"]+fee))
            return values
        def show(v):
            return f"{median(v):.3f} [{min(v):.3f}, {max(v):.3f}]"
        matched = ratios("informed")
        print(f"| {project} | {show(ratios('ninja'))} | {show(matched)} | {sum(x>1 for x in matched)}/7 | "
              f"{show(ratios('informed',True))} | {show(ratios('ninja',True))} |")
    print("\n## Complete build and run times in ms")
    print("\n| Project | Block | Prior | Fresh Ninja | Informed Ninja | Longest |")
    print("|:--|--:|--:|--:|--:|--:|")
    for r in rows:
        times = [r["calibration"]["wall"], *[r["runs"][k]["wall"] for k in METHODS]]
        print(f"| {r['project']} | {r['block']+1} |", " | ".join(f"{t/1e6:.2f}" for t in times),"|")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"transfer.json"
    render(json.loads(path.read_text()))
