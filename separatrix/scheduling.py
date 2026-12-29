"""Largest-processing-time list scheduling for independent compile tasks."""
from statistics import median


def profiles(lines):
    """Return last measured action durations in milliseconds from a Ninja log."""
    observations = {}
    for line in lines:
        if line.startswith("#"):
            continue
        start, end, _, name, *_ = line.rstrip("\n").split("\t")
        value = int(end)-int(start)
        if value < 0:
            raise ValueError("Negative Ninja duration")
        observations[name] = value
    return observations


def longest_first(targets, history):
    """Sort known tasks by cost, using the median for new tasks and lexical ties."""
    targets = sorted(targets)
    if len(set(targets)) != len(targets):
        raise ValueError("Duplicate target")
    fallback = median(history.values()) if history else 0
    return sorted(targets, key=lambda name: -history.get(name, fallback))


def largest_sources_first(sources, root):
    """Order independent compile declarations. Keep link inputs in original order."""
    paths = list(sources)
    return longest_first(paths, {p: (root/p).stat().st_size for p in paths})
