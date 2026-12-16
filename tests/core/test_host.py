from local_models.core import host

SWAP = "total = 65536.00M  used = 1024.50M  free = 64511.50M  (encrypted)"


def reader(values):
    return lambda name: values.get(name, "")


def test_memory_admits_only_inside_rule_nine():
    ok = host.memory(reader({"vm.swapusage": SWAP, "kern.memorystatus_vm_pressure_level": "1"}))
    assert ok == host.Memory(1024.5, 1) and ok.admits
    warning = host.memory(
        reader({"vm.swapusage": SWAP, "kern.memorystatus_vm_pressure_level": "2"})
    )
    assert not warning.admits
    full = host.Memory(host.SWAP_LIMIT_MIB, 1)
    assert not full.admits


def test_unreadable_memory_never_admits():
    blank = host.memory(reader({}))
    assert blank == host.Memory(None, None) and not blank.admits


def test_sysctl_reads_a_real_value():
    assert host._sysctl("hw.ncpu").isdigit()
    assert host._sysctl("no.such.name") == ""


def test_ticket_and_peak():
    assert host.in_ticket({host.TICKET_ENV: "token"})
    assert not host.in_ticket({})
    assert host.peak_rss_gb() > 0
