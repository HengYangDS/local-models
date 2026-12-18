import os
import subprocess
import sys
import time

from local_models.core import host


class Pipe:
    def __init__(self, text):
        self.text = text

    def read(self):
        return self.text


def answers(monkeypatch, by_command):
    monkeypatch.setattr(host.os, "popen", lambda command: Pipe(by_command[command]))


SWAP = "/usr/sbin/sysctl -n vm.swapusage"
PRESSURE = "/usr/sbin/sysctl -n kern.memorystatus_vm_pressure_level"


def test_swap_used_reads_sysctl(monkeypatch):
    answers(monkeypatch, {SWAP: "total = 96.00M  used = 1234.50M  free = 0.00M"})
    assert host.swap_used_mib() == 1234.5


def test_pressure_level_reads_sysctl(monkeypatch):
    answers(monkeypatch, {PRESSURE: "1\n"})
    assert host.pressure_level() == 1


def test_unreadable_readings_are_none(monkeypatch):
    answers(monkeypatch, {SWAP: "garbage", PRESSURE: "x\n"})
    assert host.swap_used_mib() is None
    assert host.pressure_level() is None


def test_stop_group_of_an_exited_unreaped_leader_reads_as_gone():
    # macOS answers EPERM, not ESRCH, for a group whose only member is an exited leader that has
    # not been reaped; the 2026-12-19 answer-score run crashed on it while llama-server exited.
    child = subprocess.Popen([sys.executable, "-c", "pass"], start_new_session=True)
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        try:
            os.killpg(child.pid, 0)
        except PermissionError, ProcessLookupError:
            break
        time.sleep(0.05)
    assert host.stop_group(child, grace=0.2) is False
    assert child.returncode == 0
