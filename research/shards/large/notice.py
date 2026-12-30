"""A local callback for provisional failure events, reconciled after execution."""

import json
import socket
import subprocess
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter_ns as clock


def receive(channel, start):
    notices = []
    while True:
        payload = channel.recv(65536)
        if not payload:
            break
        node, phase, stamp = json.loads(payload)
        received = clock() - start
        notices.append([node, phase, stamp - start, received])
        print(
            json.dumps({"provisional": node, "phase": phase, "received_ns": received}),
            flush=True,
        )
    return notices


def launch(cmd, base, env, start):
    if start is None:
        raise ValueError("Notification requires feedback timing")
    reader, writer = socket.socketpair(socket.AF_UNIX, socket.SOCK_DGRAM)
    with reader, writer, ThreadPoolExecutor(max_workers=1) as pool:
        reader.settimeout(190)
        worker = pool.submit(receive, reader, start)
        fd = writer.fileno()
        try:
            proc = subprocess.run(
                cmd,
                cwd=base,
                env={**env, "D159_FD": str(fd)},
                pass_fds=(fd,),
                capture_output=True,
                timeout=180,
                check=False,
            )
        finally:
            writer.send(b"")
        return proc, worker.result()


def audit(run, wall):
    expected = []
    for phase, key in (("call", "reports_ns"), ("setup", "setup_ns")):
        if run.get(key):
            node, stamp = run[key][0]
            expected.append([node, phase, stamp])
    observed = run["notices"]
    if [row[:3] for row in observed] != sorted(expected, key=lambda row: row[2]):
        raise ValueError("Missing or unexpected notification")
    last = 0
    for _, _, stamp, received in observed:
        if (
            type(received) is not int
            or not 0 < stamp <= received < wall
            or received < last
        ):
            raise ValueError("Notification timing drift")
        last = received
