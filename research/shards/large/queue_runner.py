"""D48. Pull a new batch after the previous batch's teardown."""

from time import perf_counter_ns as clock


def claim(log, worker, count):
    import fcntl

    fcntl.flock(log, fcntl.LOCK_EX)
    try:
        index = log.seek(0, 2)
        if index < count:
            log.write(bytes([worker]))
        return index
    finally:
        fcntl.flock(log, fcntl.LOCK_UN)


def run(session, order, data):
    worker = order["worker"]
    plan = data["batches"]
    shards = [[], [], []]
    data.update(shards=shards, claims=[], dispatch_ns=0)

    def run_batch(batch):
        shards[worker].extend(batch)
        for k, i in enumerate(batch):
            item = session.items[i]
            following = session.items[batch[k + 1]] if k + 1 < len(batch) else None
            item.ihook.pytest_runtest_protocol(item=item, nextitem=following)
            if session.shouldfail:
                raise session.Failed(session.shouldfail)
            if session.shouldstop:
                raise session.Interrupted(session.shouldstop)

    if "private" in data:
        run_batch(data.pop("private"))
    with open(order["queue"], "ab", buffering=0) as log:
        while True:
            start = clock()
            j = claim(log, worker, len(plan))
            data["dispatch_ns"] += clock() - start
            if j >= len(plan):
                break
            data["claims"].append(j)
            batch = plan[j]
            run_batch(batch)
    return True


class TailClaims:
    """Replay only unseen owner bytes while holding the same lock as claim()."""

    def __init__(self, count, tail):
        if type(tail) is not int or not 0 <= tail <= count:
            raise ValueError("Invalid tail")
        self.count = count
        self.tail = tail
        self.seen = 0
        self.right = 0

    def claim(self, log, worker):
        import fcntl

        fcntl.flock(log, fcntl.LOCK_EX)
        try:
            log.seek(self.seen)
            updates = log.read()
            self.seen += len(updates)
            self.right = min(self.tail, self.right + updates.count(0))
            if self.seen >= self.count:
                return self.count
            index = (
                self.count - 1 - self.right
                if worker == 0 and self.right < self.tail
                else self.seen - self.right
            )
            if log.write(bytes([worker])) != 1:
                raise OSError("Incomplete claim")
            return index
        finally:
            fcntl.flock(log, fcntl.LOCK_UN)
