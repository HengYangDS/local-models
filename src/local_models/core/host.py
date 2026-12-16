"""Host readings the evaluations need: memory under host admission rule 9, peak memory, the ticket.

Every function reads; none changes the host.
"""

import os
import re
import resource
import subprocess
from dataclasses import dataclass

# Rule 9 of the host admission rules: a ticket enters only below this swap and at pressure 1.
SWAP_LIMIT_MIB = 32 * 1024
TICKET_ENV = "ETHOS_HOST_ADMISSION"


@dataclass(frozen=True)
class Memory:
    """The two readings rule 9 checks; None where the reading failed."""

    swap_used_mib: float | None
    pressure_level: int | None

    @property
    def admits(self) -> bool:
        """True only when both readings were read and both are inside the rule."""
        return (
            self.swap_used_mib is not None
            and self.pressure_level is not None
            and self.swap_used_mib < SWAP_LIMIT_MIB
            and self.pressure_level == 1
        )


def _sysctl(name: str) -> str:
    done = subprocess.run(
        ["/usr/sbin/sysctl", "-n", name], capture_output=True, text=True, check=False
    )
    return done.stdout.strip() if done.returncode == 0 else ""


def memory(read=_sysctl) -> Memory:
    """Read swap used and the kernel's memory-pressure level (1 normal, 2 warning, 4 critical)."""
    swap = re.search(r"used = ([0-9.]+)M", read("vm.swapusage"))
    level = read("kern.memorystatus_vm_pressure_level")
    return Memory(
        float(swap.group(1)) if swap else None,
        int(level) if level.isdigit() else None,
    )


def peak_rss_gb() -> float:
    """This process's peak resident size in GB (macOS reports ru_maxrss in bytes)."""
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2)


def in_ticket(environ=os.environ) -> bool:
    """True when this process runs as the child of an ETHOS host ticket."""
    return bool(environ.get(TICKET_ENV))
