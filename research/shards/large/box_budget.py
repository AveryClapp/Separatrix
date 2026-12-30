"""Account for measured gains and losses against single-model dispatch."""

from statistics import mean, median

from . import budget, transfer_report


def parts(item):
    job = item["job"]
    before = item["restore_ns"] + item["load_ns"]
    values = (3 * before, *budget.parts(job))
    total = 3 * (job["wall_ns"] + before)
    if sum(values) != total:
        raise ValueError("Wall accounting drift")
    return (*values, total)


def render():
    print("""# D135–138 · scope for reducing imbalance

Extend [D109](BUDGET.md) to the matched full-cache experiments.
Each row subtracts the candidate from single, so positive means
savings. Values are means in ms and add up to rounding. Before
includes profile read and restore. Phases and other process
time are worker averages. Gap is longest minus average process
duration. Outside includes preparation, launch skew and final
checks. Elapsed time includes waiting. This is an accounting
identity and does not identify the cause of changes.

| Panel | Candidate | Before | Phases | Other | Gap | Outside | Total |
|:--|:--|--:|--:|--:|--:|--:|--:|""")
    ceilings = []
    for project in ("mixed", "graph", "numerical", "pooled"):
        data = transfer_report.archive(project, box=True)
        transfer_report.verify(data, project, box=True)
        rows = [r["targets"] for r in data["rows"]]
        base = [parts(row["single_full"]) for row in rows]
        gaps = [v[3] / v[-1] for v in base]
        ceilings.append(
            f"| {project} | {median(gaps):.2%} | {max(gaps):.2%} | {sum(g >= 0.02 for g in gaps)} |"
        )
        for policy in ("box", "live", "median"):
            samples = []
            for row, control in zip(rows, base):
                other = parts(row[policy + "_full"])
                samples.append([a - b for a, b in zip(control, other)])
            print(
                f"| {project} | {policy} | "
                + " | ".join(f"{mean(c) / 3e6:.2f}" for c in zip(*samples))
                + " |"
            )
    print("""
If only worker imbalance changed, even perfect equalization could
save at most the following fractions of single-model target time
including restore. This holds summed worker time and all outside
costs fixed. It allows arbitrary redistribution without overhead.

| Panel | Median | Maximum | Blocks with at least 2% |
|:--|--:|--:|--:|""")
    print("\n".join(ceilings))


if __name__ == "__main__":
    render()
