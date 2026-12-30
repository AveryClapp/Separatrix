"""Local bytecode selection for immutable, trusted experiment environments."""

import os
import struct
import sys
import sysconfig
from concurrent.futures import ThreadPoolExecutor
from importlib.util import MAGIC_NUMBER
from pathlib import Path

from .run import ROOT

SUFFIX = f".{sys.implementation.cache_tag}.pyc"
RULES = (
    "directory",
    "none",
    "full",
    "large",
    "shared",
    "threaded",
    "bound",
    "bounded",
    "compact",
)
# Floor of the maximum D129 crossover. See import_cost.fit.
CUTOFF = 14_173
POPCOUNT = (0, 1, 1, 2, 1, 2, 2, 3)


def roots(site):
    return {
        "wheel": site,
        "stdlib": Path(sysconfig.get_path("stdlib")),
        "harness": ROOT / "research",
    }


def cached(prefix, source):
    return prefix / source.parent.relative_to("/") / (source.stem + SUFFIX)


def catalog(prefix, site, job):
    snapshots = [(set(r.pop("at_start")), set(r.pop("at_finish"))) for r in job["runs"]]
    result = {}
    for label, root in roots(site).items():
        base = prefix / root.relative_to("/")
        for path in base.rglob("*" + SUFFIX):
            if path.is_symlink() or not path.is_file():
                continue
            rel = path.relative_to(base)
            if "site-packages" in rel.parts:
                continue
            key = label + "/" + str(rel)[: -len(SUFFIX)] + ".py"
            masks = [
                sum(1 << w for w, s in enumerate(snapshots) if str(path) in s[k])
                for k in range(2)
            ]
            result[key] = [path.stat().st_size, *masks]
    return dict(sorted(result.items()))


def choose(entries, rule):
    if rule not in RULES:
        raise ValueError("Unknown reuse rule")
    if rule == "none":
        return []
    if rule in ("bound", "bounded", "compact"):
        return sorted(n for n, entry in entries.items() if entry[0] > CUTOFF)
    if rule in ("full", "threaded", "directory"):
        return sorted(entries)

    def priority(name):
        size, start, finish = entries[name]
        count = (POPCOUNT[start] + POPCOUNT[finish]) if rule == "shared" else 0
        return -count, -size, name

    left = sum(row[0] for row in entries.values()) // 2
    chosen = []
    for name in sorted(entries, key=priority):
        size = entries[name][0]
        if size <= left:
            chosen.append(name)
            left -= size
    return chosen


def eligible(pyc, before, after):
    if pyc.is_symlink() or before.is_symlink() or after.is_symlink():
        return False
    try:
        with pyc.open("rb") as f:
            header = f.read(16)
        if len(header) != 16 or header[:4] != MAGIC_NUMBER:
            return False
        flags, stamp, size = struct.unpack("<III", header[4:])
        if flags:
            return False
        for path in (before, after):
            stat = path.stat()
            if int(stat.st_mtime) & 0xFFFFFFFF != stamp or stat.st_size != size:
                return False
        return before.read_bytes() == after.read_bytes()
    except FileNotFoundError:
        return False


def restore(entries, rule, old_site, source, dest):
    old = roots(old_site)
    new = roots(Path(sysconfig.get_path("platlib")))
    selected = choose(entries, rule)
    if rule in ("directory", "compact"):
        from .directory import restore as grouped

        return grouped(selected, old, new, source, dest)

    def link(name):
        label, relative = name.split("/", 1)
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts or path.suffix != ".py":
            raise ValueError("Invalid cache path")
        before, after = old[label] / path, new[label] / path
        original = cached(source, before)
        if eligible(original, before, after):
            target = cached(dest, after)
            target.parent.mkdir(exist_ok=True, parents=True)
            os.link(original, target)
            return True
        return False

    def batch(names):
        return [name for name in names if link(name)]

    if rule not in ("threaded", "bounded"):
        return batch(selected)
    parts = [selected[i::3] for i in range(3)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        linked = set().union(*pool.map(batch, parts))
    return [name for name in selected if name in linked]
