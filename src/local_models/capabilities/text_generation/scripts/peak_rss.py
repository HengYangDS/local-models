"""Sample a llama-server's resident size until the host ticket log says RELEASED.

Writes the peak resident size (GiB) and the `ollama ps` line of the model to an output file
every five seconds, so a run whose memory matters leaves its own reading beside its evidence.

Usage: peak_rss.py ticket.log out.txt model-blob-name
"""

import pathlib
import subprocess
import sys
import time

log, out, blob = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
peak, ctx = 0, ""
while "RELEASED" not in (log.read_text() if log.exists() else ""):
    pids = subprocess.run(
        ["pgrep", "-f", f"llama-server --model .*{blob}"], capture_output=True, text=True
    ).stdout.split()
    for pid in pids:
        rss = subprocess.run(
            ["ps", "-o", "rss=", "-p", pid], capture_output=True, text=True
        ).stdout.strip()
        if rss:
            peak = max(peak, int(rss))
    if pids and not ctx:
        ctx = next(
            (
                line
                for line in subprocess.run(
                    ["ollama", "ps"], capture_output=True, text=True
                ).stdout.splitlines()
                if "qwen4" in line
            ),
            "",
        )
    out.write_text(f"peak {peak / 1048576:.1f} GiB\n{ctx}\n")
    time.sleep(5)
