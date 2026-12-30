"""D109. Account for warm wall-time differences without fitting a model."""

from statistics import mean

from . import live


def parts(job):
    """Exact integer accounting in worker-ns, three times wall time."""
    runs = job["runs"]
    times = [r["process_ns"] for r in runs]
    phases = 1000 * sum(sum(r["us"]) for r in runs)
    if (
        len(times) != 3
        or min(times) <= 0
        or max(times) > job["wall_ns"]
        or phases > sum(times)
    ):
        raise ValueError("Invalid worker budget")
    return (
        phases,
        sum(times) - phases,
        3 * max(times) - sum(times),
        3 * (job["wall_ns"] - max(times)),
    )


def render():
    print("# D109 · where live scheduling saves time")
    print("""
Exploratory accounting on D104–108. Each row compares a baseline
with robust on the same seven blocks. Positive values are mean ms
saved. Means keep the components additive up to rounding. Each job
uses three concurrent workers.

* Phases and other process time are averages across workers.
  Other includes collection, startup, worker planning and dispatch.
* Imbalance is the longest worker duration minus the average.
* Outside is wall minus the longest process. It includes preparation,
  launch skew and final checks.
* Wall excludes loading and prior jobs, as in the warm results.

These are elapsed durations. They do not measure CPU consumption
or identify causal effects. Even perfect redistribution at unchanged
total process time and outside cost could save only the imbalance.

| Panel | Baseline | Phases | Other | Imbalance | Outside | Wall |
|:--|:--|--:|--:|--:|--:|--:|""")
    ceilings = []
    for project in live.STUDIES:
        data = live.archive(project)
        live.verify(data, project)
        scouts = [row["scout"]["job"] for row in data["rows"]]
        gaps = [parts(t)[2] / (3 * t["wall_ns"]) for t in scouts]
        savings = []
        for row in data["rows"]:
            a, b = row["scout"]["job"], row["robust"]["job"]

            def collect(t):
                return sum(sum(r["collect_ns"]) for r in t["runs"])

            savings.append((collect(a) - collect(b)) / 3e6)
        ceilings.append(
            f"| {project} | {mean(gaps):.2%} | {max(gaps):.2%} | {mean(savings):.2f} |"
        )
        for method in live.METHODS[:-1]:
            samples = []
            for row in data["rows"]:
                a, b = row[method]["job"], row["robust"]["job"]
                diff = [x - y for x, y in zip(parts(a), parts(b))]
                samples.append([*diff, 3 * (a["wall_ns"] - b["wall_ns"])])
            print(
                f"| {project} | {method} | "
                + " | ".join(f"{mean(col) / 3e6:.2f}" for col in zip(*samples))
                + " |"
            )

    print("""
## Scope for further balancing

These fractions are scout imbalance divided by warm scout wall.
They bound the benefit from redistributing existing work alone,
holding summed durations and outside cost fixed. The final column
separately shows mean per-worker collection time saved by robust
against scout in ms, already included in Other above.

| Panel | Mean fraction | Largest fraction | Collection saved |
|:--|--:|--:|--:|""")
    print("\n".join(ceilings))


if __name__ == "__main__":
    render()
