"""Local reuse for deterministic byte filters with fixed, explicitly versioned tools.

Only suitable for commands whose *entire* observable behavior is their exit
and output streams given argv and stdin. No side effects or hidden dependencies.
"""
from dataclasses import dataclass
from hashlib import sha256
import subprocess


@dataclass(frozen=True)
class Filter:
    argv: tuple[str, ...]
    stdin: bytes
    context: str

    def __post_init__(self):
        if (not isinstance(self.context, str) or not self.context or not self.argv
                or not isinstance(self.argv, tuple) or not all(isinstance(x, str) for x in self.argv)
                or not isinstance(self.stdin, bytes)):
            raise ValueError("Require immutable input, command and toolchain context")

    def run(self):
        p = subprocess.run(self.argv, input=self.stdin, capture_output=True, timeout=60)
        return p.returncode, p.stdout, p.stderr


class Accelerator:
    """Last successful result per slot, for one trusted process. No shared state."""
    def __init__(self):
        self._entries = {}

    def run(self, slot, task):
        key = (task.context, tuple(task.argv), sha256(task.stdin).digest())
        old = self._entries.get(slot)
        if old and old[0] == key and old[1] == task.stdin:
            return old[2], True
        result = task.run()
        if result[0] == 0:
            self._entries[slot] = key, task.stdin, result
        return result, False


class Batch:
    """Fixed-layout local cache. A miss re-executes the entire affected group."""
    def __init__(self, ends):
        self.ends = tuple(ends)
        if not self.ends or any(type(j) is not int or j <= i
                                for i, j in zip((0,) + self.ends, self.ends)):
            raise ValueError("Expected strictly increasing positive ends")
        self._groups = {}

    def run(self, tasks):
        tasks = tuple(tasks)
        if len(tasks) != self.ends[-1]:
            raise ValueError("Task count must match layout")
        outputs, executed = [], []
        start = 0
        for end in self.ends:
            group = tasks[start:end]
            key = tuple((t.context, t.argv, sha256(t.stdin).digest()) for t in group)
            entry = self._groups.get(end)
            if entry and key == entry[0] and group == entry[1]:
                results = entry[2]
            else:
                results = tuple(t.run() for t in group)
                executed.extend(range(start, end))
                if all(code == 0 for code, _, _ in results):
                    self._groups[end] = key, group, results
            outputs.extend(results)
            start = end
        return outputs, executed
