"""D94. Profile amortization under fixed replay costs."""

from statistics import median

from . import combined_report, fresh_report
from .id_cost import threshold


def costs(load, calibration, rows, method):
    savings = []
    for row in rows:
        savings.append(row["scout"]["wall_ns"] - row[method]["wall_ns"])
    # Both policies run on every use. Only the profile reader pays load.
    gain = median(savings)
    return (
        gain,
        threshold(calibration + load, gain),
        [threshold(calibration, s - load) for s in (min(savings), gain, max(savings))],
    )


def panels():
    for panel, project in enumerate(
        ("scout_stress", "scout_scipy", "scout_array", "pandas", "scipy"), 89
    ):
        if panel < 92:
            data = combined_report.archive(project)
            pairs, _ = combined_report.verify(data, project)
            load = data["load_ns"]
            calibration = sum(p["source"]["jobs"][0]["wall_ns"] for p in pairs)
            rows = data["rows"]
            method = "adaptive"
        else:
            data = fresh_report.archive(project)
            fresh_report.verify(data, project)
            target = data["target"]
            load = target["load_ns"] + target["rebuild_ns"]
            calibration = sum(j["wall_ns"] for j in data["source"]["jobs"])
            rows = target["rows"]
            method = "lpt"
        yield panel, load, calibration, rows, method


def render():
    print("# D94 · modeled profile reuse against scout")
    print(
        "\nEach workload uses its measured profile cost and paired warm wall savings in ms. A positive saving favors the profiled scheduler. Reuse counts are the first integer number of identical jobs at which its cumulative wall is lower.\n"
    )
    print(
        "| Panel | Warm method | Calibration | Load | Saving | Load once | Reload each time | Range with reload |"
    )
    print("|:--|:--|--:|--:|--:|--:|--:|:--|")
    for panel, load, calibration, rows, method in panels():
        gain, once, (high, typical, low) = costs(load, calibration, rows, method)
        print(
            f"| D{panel} | {method} | {calibration / 1e6:.2f} | {load / 1e6:.2f} | {gain / 1e6:.2f} | {once or 'never'} | {typical or 'never'} | {low or 'never'} to {high or 'never'} |"
        )
    print(
        "\nThe model pays calibration once, then either loads history once or reloads it on every job. The range substitutes the best and worst observed paired savings for the median. It measures sensitivity to the observed timings. No refresh, invalidation or change in workload is modeled. Profiles already available at no acquisition cost would change these thresholds."
    )
    print(
        "\nD89–91 use one source job per suite and load the combined study archives, including validation rows. D92–93 use three source jobs and load only source history. Archive loading overstates what a compact production profile would require. Warm timings already include scheduling, worker startup, collection and validation."
    )


if __name__ == "__main__":
    render()
