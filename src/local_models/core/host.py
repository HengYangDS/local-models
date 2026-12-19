"""The host's memory readings and process-group stop as the heavy measurement scripts read them.

The readings for entry to heavy work are the host's rule 9, which this repository does not copy.
During a run a heavy script stops the process group it started at this repository's stop lines,
32 GiB of swap in use or the kernel's memory-pressure level 2, and it reads the memory available
to a new load before it starts one.
Measurement scripts import this module in their runtimes' own interpreters, so it stays standard
library only and parseable by Python 3.11.
"""

import os
import re
import signal
import subprocess
import time

SWAP_STOP_MIB = 32 * 1024  # the swap stop line during a run


def swap_used_mib() -> float | None:
    """Swap in use now, from sysctl; None when it cannot be read, which also stops the batch."""
    text = os.popen("/usr/sbin/sysctl -n vm.swapusage").read()
    found = re.search(r"used = ([0-9.]+)M", text)
    return float(found.group(1)) if found else None


def available_mib() -> float | None:
    """An upper estimate of the memory a new load can take without paging others out, from vm_stat.

    Free, file-backed (the page cache, which the kernel drops rather than writes to swap) and
    purgeable pages; None when vm_stat cannot be read. It can overstate: file-backed pages
    include running processes' active files, and the kernel may compress anonymous pages before
    it drops file pages.
    """
    text = os.popen("/usr/bin/vm_stat").read()
    size = re.search(r"page size of (\d+) bytes", text)
    counts = [
        re.search(rf"^{name}:\s+(\d+)\.", text, re.M)
        for name in ("Pages free", "File-backed pages", "Pages purgeable")
    ]
    if size is None or None in counts:
        return None
    return sum(int(found.group(1)) for found in counts) * int(size.group(1)) / 2**20


def pressure_level() -> int | None:
    """The kernel's memory-pressure level: 1 normal, 2 warning. Swap can still look small at 2."""
    try:
        return int(
            os.popen("/usr/sbin/sysctl -n kern.memorystatus_vm_pressure_level").read().strip()
        )
    except ValueError:
        return None


def memory_stop_reason(used: float | None, level: int | None) -> str:
    """Why a heavy script stops now, from one swap and pressure reading; "" when both hold.

    32 GiB of swap is the stop line during a run; pressure 2 means the system is already
    compressing and reclaiming, which is just as unsafe midway through a run.
    """
    if used is None:
        return "swap-unreadable"
    if used >= SWAP_STOP_MIB:
        return "swap"
    if level is not None and level >= 2:
        return "pressure"
    return ""


def signal_group(child, signum: int) -> bool:
    """Send `signum` (0 only checks) to the child's process group; False when no member is left.

    macOS answers EPERM, not ESRCH, for a group whose only member is an exited leader that has not
    been reaped, so the leader is reaped and the group asked once more; EPERM while the leader
    still runs is a real refusal and is raised. The reap waits up to a second rather than polls,
    because `poll()` reads None while another thread holds the child's wait lock.
    """
    try:
        os.killpg(child.pid, signum)
        return True
    except ProcessLookupError:
        return False
    except PermissionError as error:
        try:
            child.wait(timeout=1)
        except subprocess.TimeoutExpired:
            raise error from None
    try:
        os.killpg(child.pid, signum)
        return True
    except ProcessLookupError:
        return False


def stop_group(child, grace: float = 10.0) -> bool:
    """Stop the child's process group: SIGTERM, then SIGKILL after `grace`; False if already gone.

    A child stuck in a model runtime can ignore SIGTERM, and grandchildren can outlive the child,
    so wait on the group itself rather than on the child alone.
    """
    if not signal_group(child, signal.SIGTERM):
        return False
    deadline = time.monotonic() + grace
    while True:
        if child.poll() is None:
            try:
                child.wait(timeout=max(0.0, min(0.1, deadline - time.monotonic())))
            except subprocess.TimeoutExpired:
                pass
        if not signal_group(child, 0):
            return True
        if time.monotonic() >= deadline:
            break
        time.sleep(0.05)
    signal_group(child, signal.SIGKILL)
    if child.poll() is None:
        child.wait()
    return True
