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
