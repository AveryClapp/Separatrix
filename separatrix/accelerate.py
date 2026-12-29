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
        if not self.context or not self.argv or not isinstance(self.stdin, bytes):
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
