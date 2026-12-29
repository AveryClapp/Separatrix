"""D5. Pack fixed inputs once, hash the entire packed input on every dispatch."""
from hashlib import sha256
from struct import pack

from .goal import main


def capture(root):
    chunks = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("Symlink outside input contract")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError("Non-regular input")
        name = path.relative_to(root).as_posix().encode()
        data = path.read_bytes()
        chunks.extend((pack(">QQQ", len(name), path.stat().st_mode, len(data)), name, data))
    if not chunks:
        raise ValueError("Empty input")
    return b"".join(chunks)


class Snapshots:
    def __init__(self):
        self.packed = {}

    def __call__(self, root):
        if root not in self.packed:
            self.packed[root] = capture(root)
        return sha256(self.packed[root]).digest()

    def verify(self):
        for root, original in self.packed.items():
            if capture(root) != original:
                raise ValueError("Input changed inside immutable block")


if __name__ == "__main__":
    main(Snapshots)
