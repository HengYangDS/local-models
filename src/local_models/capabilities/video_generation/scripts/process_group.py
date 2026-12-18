"""Stop a clip's process group so a child that ignores SIGTERM cannot hang the run."""

import os
import signal
import subprocess
import time


def stop_group(child, grace: float = 10.0) -> bool:
    """Stop the child's process group: SIGTERM, then SIGKILL after `grace`; False if already gone.

    A child stuck in MLX can ignore SIGTERM, and grandchildren can outlive the child, so wait
    on the group itself rather than on the child alone.
    """
    try:
        os.killpg(child.pid, signal.SIGTERM)
    except ProcessLookupError:
        return False
    deadline = time.monotonic() + grace
    while True:
        if child.poll() is None:
            try:
                child.wait(timeout=max(0.0, min(0.1, deadline - time.monotonic())))
            except subprocess.TimeoutExpired:
                pass
        try:
            os.killpg(child.pid, 0)
        except ProcessLookupError:
            return True
        if time.monotonic() >= deadline:
            break
        time.sleep(0.05)
    try:
        os.killpg(child.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    if child.poll() is None:
        child.wait()
    return True
