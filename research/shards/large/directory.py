"""POSIX directory-relative restore for trusted, immutable local wheels."""

import errno
import os
import stat
import struct
from contextlib import ExitStack
from importlib.util import MAGIC_NUMBER
from pathlib import Path

from .import_cache import SUFFIX


def directory(stack, path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    stack.callback(os.close, fd)
    return fd


def eligible(cache, before, after, name, compiled):
    try:
        with ExitStack() as stack:

            def read_fd(parent, leaf):
                fd = os.open(
                    leaf, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent
                )
                stack.callback(os.close, fd)
                return fd

            pyc = read_fd(cache, compiled)
            if not stat.S_ISREG(os.fstat(pyc).st_mode):
                return False
            header = os.read(pyc, 16)
            if len(header) != 16 or header[:4] != MAGIC_NUMBER:
                return False
            flags, stamp, size = struct.unpack("<III", header[4:])
            if flags:
                return False
            left = read_fd(before, name)
            right = left if before == after else read_fd(after, name)
            a = os.fstat(left)
            b = a if left == right else os.fstat(right)
            if any(
                not stat.S_ISREG(s.st_mode)
                or int(s.st_mtime) & 0xFFFFFFFF != stamp
                or s.st_size != size
                for s in (a, b)
            ):
                return False
            if os.path.samestat(a, b):
                return True
            body = os.read(left, size + 1)
            return len(body) == size and body == os.read(right, size + 1)
    except OSError as exc:
        if exc.errno in (errno.ENOENT, errno.ELOOP):
            return False
        raise


def restore(selected, old, new, source, dest, *, collisions=None):
    groups = {}
    for name in selected:
        label, relative = name.split("/", 1)
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts or path.suffix != ".py":
            raise ValueError("Invalid cache path")
        groups.setdefault((label, path.parent), []).append(
            (name, path.name, path.stem + SUFFIX)
        )

    linked = set()
    for (label, parent), files in groups.items():
        before, after = old[label] / parent, new[label] / parent
        with ExitStack() as stack:
            try:
                cache = directory(stack, source / before.relative_to("/"))
                left = directory(stack, before)
                right = left if before == after else directory(stack, after)
            except FileNotFoundError:
                continue
            target = None
            for name, leaf, compiled in files:
                if not eligible(cache, left, right, leaf, compiled):
                    continue
                if target is None:
                    path = dest / after.relative_to("/")
                    path.mkdir(exist_ok=True, parents=True)
                    target = directory(stack, path)
                try:
                    os.link(
                        compiled,
                        compiled,
                        src_dir_fd=cache,
                        dst_dir_fd=target,
                        follow_symlinks=False,
                    )
                except FileExistsError:
                    if collisions is None or not stat.S_ISREG(
                        os.stat(compiled, dir_fd=target, follow_symlinks=False).st_mode
                    ):
                        raise
                    collisions.append(name)
                    continue
                linked.add(name)
    return [name for name in selected if name in linked]
