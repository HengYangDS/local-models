import sys
import types

import pytest

from local_models.core import catalog, evaluations, paths


def runtimes(**kinds):
    return catalog.Catalog(
        {},
        {},
        {
            name: catalog.Runtime(name, kind, f"/rt/{name}", args=("-x",) if kind else ())
            for name, kind in kinds.items()
        },
        {},
        {},
    )


def test_ticket_is_read_from_the_environment():
    assert evaluations.in_ticket({evaluations.TICKET_ENV: "token"}) is True
    assert evaluations.in_ticket({}) is False


def test_a_script_without_a_runtime_runs_in_this_python():
    script = evaluations.Script("probe.py", args=("gen",))
    command = evaluations.command(script, "text-generation", runtimes())
    assert command == [
        sys.executable,
        "-I",
        f"{paths.scripts('text-generation')}/probe.py",
        "gen",
    ]


def test_a_script_runs_in_its_runtimes_python():
    script = evaluations.Script("asr.py", "py")
    command = evaluations.command(script, "speech-recognition", runtimes(py="interpreter"))
    assert command[:3] == ["/rt/py", "-x", "-I"]
    assert command[3].endswith("speech_recognition/scripts/asr.py")


@pytest.mark.parametrize("name", ["gone", "srv"])
def test_a_script_needs_a_declared_interpreter(name):
    with pytest.raises(catalog.Invalid, match=name):
        evaluations.command(evaluations.Script("x.py", name), "c", runtimes(srv="server"))


def test_a_module_entry_carries_its_module():
    module = types.ModuleType("m")
    assert evaluations.Module(module, heavy=True).heavy
