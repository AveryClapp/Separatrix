"""Offline sensitivity analysis. All costs are nanoseconds, all intervals half open."""
import json
from statistics import median

from .goal import NAMES, versions
from .report import DATA, audit


def costs(rows, names=NAMES):
    """Replay each possible interval as a last-success cache using full-run costs."""
    result = {}
    for i in range(len(names)):
        for j in range(i + 1, len(names) + 1):
            group = names[i:j]
            last = None
            work = 0
            for row in rows:
                current = versions(row["step"])
                key = tuple(current[n] for n in group)
                if last != key:
                    work += sum(row["runs"]["full"]["executed"][n] for n in group)
                    if not set(group).intersection(row["failed"]):
                        last = key
            result[i, j] = work
    return result


def optimal(work, n, fee):
    """Find the minimum replay cost among contiguous partitions, then fewest groups."""
    best = [(0, ())]
    for j in range(1, n + 1):
        options = [(best[i][0] + work[i, j] + fee, best[i][1] + (j,)) for i in range(j)]
        best.append(min(options, key=lambda x: (x[0], len(x[1]), x[1])))
    return best[n]


def analyze(rows):
    audit(rows)
    # A fixed hypothetical charge per compartment per transition.
    for ms in (0, 1, 10, 100, 1000):
        solutions = []
        for block in range(5):
            sample = [row for row in rows if row["block"] == block]
            work = costs(sample)
            value, cuts = optimal(work, len(NAMES), len(sample) * ms * 10**6)
            full = sum(sum(r["runs"]["full"]["executed"].values()) for r in sample)
            solutions.append((len(cuts), full / value))
        counts, ratios = zip(*solutions)
        print(f"| {ms} | {min(counts)}–{max(counts)} | {median(ratios):.3f} |")


if __name__ == "__main__":
    print("| Fee per group per transition (ms) | Optimal group count | Median full work / model cost |")
    print("|---:|---:|---:|")
    analyze(json.loads(DATA.read_text())["rows"])
