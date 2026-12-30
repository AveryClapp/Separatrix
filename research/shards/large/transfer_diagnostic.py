"""Compare the two live plans before any worker claims a file."""

from . import learn, live
from .transfer_report import archive, verify


def initial(plan):
    files, striped = plan
    return files[0] if striped else None, frozenset(
        files[int(striped) : int(striped) + 3]
    )


def metrics(item):
    job = item["job"]
    workers = [r["process_ns"] for r in job["runs"]]
    return (
        job["wall_ns"] + item["load_ns"] + item["restore_ns"],
        sum(workers),
        max(workers),
    )


def diagnose(project):
    result = archive(project)
    data = verify(result, project)
    panel = live.STUDIES[project][0]
    changes = []
    savings = []
    for row in result["rows"]:
        profile = learn.summary(data["source"]["ids"], panel, row["observed"]["job"])
        single, robust = (live.dispatch(profile, mode) for mode in ("single", "robust"))
        changes.append(
            (
                single != robust,
                initial(single) != initial(robust),
                single[0][: 3 + single[1]] != robust[0][: 3 + robust[1]],
                single[1] != robust[1],
            )
        )
        hybrid, dispatch = (row["targets"][arm] for arm in ("median_full", "live_full"))

        savings.append(
            tuple(1 - b / a for a, b in zip(metrics(hybrid), metrics(dispatch)))
        )
    return tuple(map(sum, zip(*changes))), tuple(zip(*savings))


def render():
    print("""# D130–132 · what changed before live claims?

For each original scout, reconstruct the single-model and robust
orders. Count changes among seven blocks. Initial ignores permutations
of workers. It compares the striped file, if any, and the unordered
set of three initial private files. Ordered also counts permutations
of those files across workers. Split counts changes in whether
to stripe at all. No single-model job is timed here.

Savings compare measured robust and hybrid jobs with the same full
cache. Show the paired median and observed range. Wall includes restore
and read. Sum and longest measure worker elapsed time, excluding
restore. Sum counts overlapping time and waiting. It does not measure
CPU consumption. Ranges describe these seven blocks on one machine.

| Panel | Order or split | Initial | Ordered | Split | Wall | Worker sum | Longest worker |
|:--|--:|--:|--:|--:|--:|--:|--:|""")
    for project in ("graph", "numerical", "mixed"):
        counts, savings = diagnose(project)
        cells = [project, *map(str, counts)]
        for values in savings:
            ordered = sorted(values)
            cells.append(f"{ordered[3]:.2%} [{ordered[0]:.2%}, {ordered[-1]:.2%}]")
        print("| " + " | ".join(cells) + " |")


if __name__ == "__main__":
    render()
