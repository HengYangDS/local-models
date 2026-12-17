"""The host's memory readings as the heavy measurement scripts read them.

The host's entry lines for heavy work: swap in use below 32 GiB and the kernel's memory-pressure
level normal (1). Measurement scripts import this module in their runtimes' own interpreters, so it
stays standard library only and parseable by Python 3.11.
"""

import os
import re

SWAP_STOP_MIB = 32 * 1024  # the host's entry limit for heavy work


def swap_used_mib() -> float | None:
    """Swap in use now, from sysctl; None when it cannot be read, which also stops the batch."""
    text = os.popen("/usr/sbin/sysctl -n vm.swapusage").read()
    found = re.search(r"used = ([0-9.]+)M", text)
    return float(found.group(1)) if found else None


def pressure_level() -> int | None:
    """The kernel's memory-pressure level: 1 normal, 2 warning. Swap can still look small at 2."""
    try:
        return int(
            os.popen("/usr/sbin/sysctl -n kern.memorystatus_vm_pressure_level").read().strip()
        )
    except ValueError:
        return None
