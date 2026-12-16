import io
import sys
import types

import pytest

from local_models import cli
from local_models.core import catalog, doctor, host


@pytest.fixture
def fake_catalog(monkeypatch, tmp_path):
    record = tmp_path / "pkg.tsv"
    record.write_text(f"pkg/w\t1\t{'0' * 64}\n", encoding="utf-8")
    c = catalog.Catalog({}, {}, {}, {}, {"pkg": record})
    monkeypatch.setattr(catalog, "load", lambda: c)
    return c


def run(argv):
    out = io.StringIO()
    return cli.main(argv, out), out.getvalue()


def test_doctor_reports_and_exits_by_findings(monkeypatch, fake_catalog):
    monkeypatch.setattr(doctor, "runtimes", lambda c, opener: [])
    monkeypatch.setattr(doctor, "consumers", lambda c: [])
    assert run(["doctor"]) == (0, "host matches the catalog\n")
    monkeypatch.setattr(doctor, "consumers", lambda c: ["consumers.x: differs"])
    monkeypatch.setattr(doctor, "weight_records", lambda c: ["weights.pkg: missing pkg/w"])
    code, text = run(["doctor", "--deep"])
    assert code == 1 and "weights.pkg" in text and "2 difference(s)" in text


def test_verify(fake_catalog):
    code, text = run(["verify", "pkg"])
    assert code == 1 and "missing pkg/w" in text and "pkg: differs" in text
    code, text = run(["verify", "other"])
    assert code == 2 and "known: pkg" in text


def test_invalid_catalog_exits_two(monkeypatch):
    def broken():
        raise catalog.Invalid("models.toml: [x] bad")

    monkeypatch.setattr(catalog, "load", broken)
    assert run(["doctor"]) == (2, "catalog: models.toml: [x] bad\n")


@pytest.fixture
def fake_capability(monkeypatch):
    light = types.SimpleNamespace(main=lambda argv: len(argv))
    heavy = types.SimpleNamespace(main=lambda argv: 0, HEAVY=True)
    module = types.SimpleNamespace(EVALUATIONS={"light": light, "heavy": heavy})
    monkeypatch.setattr(cli, "evaluations", lambda: {"demo": module})


def test_eval_runs_light_and_guards_heavy(monkeypatch, fake_capability):
    assert run(["eval", "demo", "light", "--limit", "3"])[0] == 2
    monkeypatch.setattr(host, "in_ticket", lambda: False)
    code, text = run(["eval", "demo", "heavy"])
    assert code == 3 and "ethos host run" in text
    monkeypatch.setattr(host, "in_ticket", lambda: True)
    assert run(["eval", "demo", "heavy"])[0] == 0
    code, text = run(["eval", "demo", "nope"])
    assert code == 2 and "known: heavy, light" in text


def test_every_capability_package_is_discovered():
    found = cli.evaluations()
    assert all(hasattr(module, "EVALUATIONS") for module in found.values())


def test_help_lists_the_three_verbs(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--help"])
    text = capsys.readouterr().out
    assert all(verb in text for verb in ("doctor", "verify", "eval"))


def test_module_entry_point(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["local-models", "verify", "x"])
    monkeypatch.setattr(catalog, "load", lambda: catalog.Catalog({}, {}, {}, {}, {}))
    assert cli.main() == 2
