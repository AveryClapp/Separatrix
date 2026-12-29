"""In-process final artifact reuse for immutable, fully declared build inputs."""
from collections import OrderedDict
from hashlib import sha256
from pathlib import Path


class Artifacts:
    """Trusted single writer and fixed toolchain. This never caches a test verdict."""
    def __init__(self, capacity=4):
        if type(capacity) is not int or capacity < 1:
            raise ValueError("Positive slot count required")
        self.capacity = capacity
        self._cache = OrderedDict()

    @property
    def retained_bytes(self):
        """Logical binary bytes, excluding input keys and Python objects."""
        return sum(map(len, self._cache.values()))

    def lookup(self, context, root, paths):
        if not context or not isinstance(context, str):
            raise ValueError("Specify the full toolchain and runtime context")
        entries = []
        root = Path(root).resolve(strict=True)
        for path in sorted(set(map(Path, paths))):
            src = root / path
            if (path.is_absolute() or ".." in path.parts or src.resolve(strict=True) != src
                    or not src.is_file()):
                raise ValueError("Expected regular relative inputs")
            entries.append((str(path), src.stat().st_mode, sha256(src.read_bytes()).digest()))
        if not entries:
            raise ValueError("Empty input set")
        key = (context, tuple(entries))
        if key in self._cache:
            self._cache.move_to_end(key)
        return key, self._cache.get(key)

    def admit(self, key, data):
        if not isinstance(data, bytes) or not data:
            raise ValueError("Expected a nonempty binary")
        self._cache[key] = data
        self._cache.move_to_end(key)
        if len(self._cache) > self.capacity:
            self._cache.popitem(last=False)
