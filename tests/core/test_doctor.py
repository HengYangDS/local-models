import io
import json
import subprocess
import sys

from local_models.core import catalog, doctor, pins


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def make(tmp_path, runtimes, consumers="", models=None):
    (tmp_path / "weights").mkdir()
    (tmp_path / "runtimes.toml").write_text(runtimes, encoding="utf-8")
    (tmp_path / "models.toml").write_text(
        models
        or '[q]\nid = "q:1"\nruntime = "ollama"\nsource = "s"\n'
        '[r]\nid = "r:1"\nruntime = "ollama"\nsource = "s"\n',
        encoding="utf-8",
    )
    (tmp_path / "capabilities.toml").write_text(
        '[text-generation]\neffect = "e"\nstatus = "chosen"\nchosen = ["q"]\n', encoding="utf-8"
    )
    (tmp_path / "consumers.toml").write_text(consumers, encoding="utf-8")
    return catalog.load(tmp_path)


SERVER = '[ollama]\nkind = "server"\nlocation = "http://h"\nversion = "0.40.22"\nshared = true\n'


def opener(version):
    def open_(url, timeout):
        if version is None:
            raise OSError("refused")
        return Response(json.dumps({"version": version}).encode())

    return open_


def test_server_version_and_reachability(tmp_path):
    c = make(tmp_path, SERVER)
    assert doctor.runtimes(c, opener("0.40.22")) == []
    assert "declared 0.40.22, found 0.41.0" in doctor.runtimes(c, opener("0.41.0"))[0]
    assert "not reachable" in doctor.runtimes(c, opener(None))[0]


def test_interpreter_presence_and_package_version(tmp_path):
    runtimes = SERVER + (
        f'[py]\nkind = "interpreter"\nlocation = "{sys.executable}"\n'
        'version = "0.0.1"\npackage = "pytest"\n'
        '[gone]\nkind = "command"\nlocation = "/no/such/tool"\n'
        f'[plain]\nkind = "command"\nlocation = "{sys.executable}"\n'
    )
    c = make(tmp_path, runtimes)
    found = doctor.runtimes(c, opener("0.40.22"))
    real = doctor._package_version([sys.executable], "pytest")
    assert real
    assert found == [
        f"runtimes.py: declared 0.0.1, found {real}",
        "runtimes.gone: /no/such/tool does not exist",
    ]


def test_package_version_of_a_missing_package():
    assert doctor._package_version([sys.executable], "no-such-package-x") == ""


def test_metadata_without_its_module_is_absent():
    # A broken editable install keeps its metadata; the module must also be found.
    assert doctor._package_version([sys.executable], "pytest", "pytest")
    assert doctor._package_version([sys.executable], "pytest", "no_such_module_x") == ""


def test_an_interpreter_that_hangs_or_cannot_start_is_absent():
    def hangs(*_, **__):
        raise subprocess.TimeoutExpired("python", 30)

    def cannot_start(*_, **__):
        raise PermissionError("not executable")

    assert doctor._package_version(["/py"], "p", run=hangs) == ""
    assert doctor._package_version(["/py"], "p", run=cannot_start) == ""


def test_consumer_pins_and_conflicting_settings(tmp_path):
    consumers = (
        '[a]\nuses = ["text-generation"]\n'
        'pins = [{ file = "fa", key = "model", capability = "text-generation",'
        ' strip = "ollama/" }]\n'
        'settings = [{ file = "fa", key = "keep", runtime = "ollama", setting = "keep_alive" }]\n'
        "[b]\nuses = []\n"
        'pins = [{ file = "fb", key = "model", capability = "text-generation" }]\n'
        'settings = [{ file = "fb", key = "keep", runtime = "ollama", setting = "keep_alive" }]\n'
        "[c]\nuses = []\n"
        'pins = [{ file = "fc", key = "model", capability = "text-generation" }]\n'
    )
    c = make(tmp_path, SERVER, consumers)
    values = {
        ("fa", "model"): "ollama/q:1",
        ("fa", "keep"): "15m",
        ("fb", "model"): "r:1",
        ("fb", "keep"): "30m",
    }

    def read(file, key):
        if (file, key) not in values:
            raise pins.Unreadable(f"{file}: missing")
        return values[(file, key)]

    found = doctor.consumers(c, read)
    assert any("consumers.b" in line and "pins 'r:1'" in line for line in found)
    assert any("consumers.c" in line and "missing" in line for line in found)
    assert any("different keep_alive: a='15m', b='30m'" in line for line in found)


def test_one_consumer_sending_two_values_is_a_conflict(tmp_path):
    consumers = (
        "[a]\nuses = []\nsettings = [\n"
        '  { file = "f", key = "one", runtime = "ollama", setting = "keep_alive" },\n'
        '  { file = "f", key = "two", runtime = "ollama", setting = "keep_alive" },\n]\n'
    )
    c = make(tmp_path, SERVER, consumers)
    found = doctor.consumers(c, lambda file, key: {"one": "5m", "two": "60s"}[key])
    assert found == ["runtimes.ollama: callers send different keep_alive: a='5m', a='60s'"]


DECLARED = SERVER + 'keep_alive = "15m"\n'
TWO_CALLERS = (
    "[a]\nuses = []\n"
    'settings = [{ file = "fa", key = "keep", runtime = "ollama", setting = "keep_alive" }]\n'
    "[b]\nuses = []\n"
    'settings = [{ file = "fb", key = "keep", runtime = "ollama", setting = "keep_alive" }]\n'
)


def test_every_caller_sends_the_declared_keep_alive(tmp_path):
    c = make(tmp_path, DECLARED, TWO_CALLERS)
    assert doctor.consumers(c, lambda file, key: "15m") == []
    found = doctor.consumers(c, lambda file, key: {"fa": "15m", "fb": "30m"}[file])
    assert found == [
        "runtimes.ollama: callers send keep_alive other than the declared '15m': b (keep)='30m'"
    ]
    found = doctor.consumers(c, lambda file, key: {"fa": "5m", "fb": "30m"}[file])
    assert found == [
        "runtimes.ollama: callers send keep_alive other than the declared '15m':"
        " a (keep)='5m', b (keep)='30m'"
    ]


def test_a_declared_keep_alive_needs_a_declared_caller(tmp_path):
    c = make(tmp_path, DECLARED)
    assert doctor.consumers(c, lambda file, key: "15m") == [
        "runtimes.ollama: no consumer declares keep_alive, declared '15m'"
    ]


def test_an_unreadable_keep_alive_is_not_a_missing_declaration(tmp_path):
    def read(file, key):
        raise pins.Unreadable(f"{file}: missing")

    c = make(tmp_path, DECLARED, TWO_CALLERS)
    assert doctor.consumers(c, read) == [
        "consumers.a (fa keep): fa: missing",
        "consumers.b (fb keep): fb: missing",
    ]


def test_other_settings_keep_the_different_values_check(tmp_path):
    consumers = (
        "[a]\nuses = []\nsettings = [\n"
        '  { file = "fa", key = "keep", runtime = "ollama", setting = "keep_alive" },\n'
        '  { file = "fa", key = "draft", runtime = "ollama", setting = "draft_num_predict" },\n]\n'
        "[b]\nuses = []\nsettings = [\n"
        '  { file = "fb", key = "keep", runtime = "ollama", setting = "keep_alive" },\n'
        '  { file = "fb", key = "draft", runtime = "ollama", setting = "draft_num_predict" },\n]\n'
    )
    values = {("fa", "keep"): "15m", ("fb", "keep"): "15m", ("fa", "draft"): 4, ("fb", "draft"): 8}
    c = make(tmp_path, DECLARED, consumers)
    assert doctor.consumers(c, lambda file, key: values[(file, key)]) == [
        "runtimes.ollama: callers send different draft_num_predict: a=4, b=8"
    ]


def test_weight_records(tmp_path):
    c = make(tmp_path, SERVER)
    record = tmp_path / "weights" / "pkg.tsv"
    record.write_text(f"pkg/w\t1\t{'0' * 64}\n", encoding="utf-8")
    c = catalog.load(tmp_path)
    assert doctor.weight_records(c, tmp_path) == ["weights.pkg: missing pkg/w"]


def test_subprocess_is_the_default_runner():
    assert doctor._package_version.__defaults__[-1] is subprocess.run


def test_a_consumer_run_names_an_existing_copy_of_the_script(tmp_path):
    script = "src/pkg/judge.py"
    real = tmp_path / "checkout" / script
    real.parent.mkdir(parents=True)
    real.write_text("", encoding="utf-8")
    consumers = (
        f'[s]\nuses = []\nruns = [{{ file = "cfg", key = "judge.args", script = "{script}" }}]\n'
    )
    c = make(tmp_path, SERVER, consumers)

    def args(value):
        return lambda file, key: value

    assert doctor.consumers(c, args([str(real)])) == []
    gone = str(tmp_path / "old" / script)
    assert doctor.consumers(c, args([gone])) == [
        f"consumers.s (cfg judge.args): {gone} does not exist"
    ]
    moved = ["/repo/bench/symphron/symphron_judge.py"]
    assert "not this repository's src/pkg/judge.py" in doctor.consumers(c, args(moved))[0]
