import pytest

from local_models.core import catalog

RUNTIMES = """
[ollama]
kind = "server"
location = "http://127.0.0.1:11434"
shared = true
keep_alive = "15m"
[uvx]
kind = "interpreter"
location = "/opt/homebrew/bin/uvx"
args = ["--from", "p", "python"]
[venv]
kind = "interpreter"
location = "build/py"
"""
MODELS = """
[qwen]
id = "qwen:1b"
runtime = "ollama"
source = "ollama:qwen"
"""
CAPABILITIES = """
[text-generation]
effect = "answer"
status = "chosen"
chosen = ["qwen"]

[translation]
effect = "translate"
status = "omitted"
reason = "the general model translates whole books"
"""
CONSUMERS = """
[hindsight]
uses = ["text-generation"]
pins = [{ file = "~/x.plist", key = "MODEL", capability = "text-generation" }]
settings = [
  { file = "~/x.plist", key = "BODY.keep_alive", runtime = "ollama", setting = "keep_alive" },
]
"""


def write(root, **overrides):
    files = {
        "runtimes.toml": RUNTIMES,
        "models.toml": MODELS,
        "capabilities.toml": CAPABILITIES,
        "consumers.toml": CONSUMERS,
        **overrides,
    }
    for name, text in files.items():
        (root / name).write_text(text, encoding="utf-8")
    (root / "weights").mkdir(exist_ok=True)
    return root


def test_a_consistent_catalog_loads(tmp_path):
    c = catalog.load(write(tmp_path))
    assert c.capability("text-generation").chosen == ("qwen",)
    assert c.consumers["hindsight"].pins == (catalog.Pin("~/x.plist", "MODEL", "text-generation"),)
    assert c.consumers["hindsight"].settings[0].setting == "keep_alive"
    assert c.runtimes["ollama"].shared
    assert c.runtimes["ollama"].keep_alive == "15m"
    uvx = c.runtimes["uvx"]
    assert uvx.python() == ["/opt/homebrew/bin/uvx", "--from", "p", "python"]
    assert c.runtimes["venv"].path() == catalog.REPO / "build" / "py"
    with pytest.raises(catalog.Invalid, match="no capability"):
        c.capability("missing")


@pytest.mark.parametrize(
    ("name", "text", "message"),
    [
        (
            "models.toml",
            '[qwen]\nid = "q"\nruntime = "mlx"\nsource = "x"\n',
            "runtime 'mlx' is not",
        ),
        (
            "models.toml",
            '[qwen]\nid = "q"\nruntime = "ollama"\nsource = "x"\nweights = "w"\n',
            "no record",
        ),
        ("models.toml", '[qwen]\nid = "q"\nruntime = "ollama"\n', "source"),
        ("runtimes.toml", '[ollama]\nkind = "grpc"\nlocation = "x"\n', "kind 'grpc'"),
        ("capabilities.toml", '[a]\neffect = "x"\nstatus = "maybe"\n', "status 'maybe'"),
        ("capabilities.toml", '[a]\neffect = "x"\nstatus = "omitted"\n', "without a reason"),
        ("capabilities.toml", '[a]\neffect = "x"\nstatus = "chosen"\n', "names no model"),
        (
            "capabilities.toml",
            '[a]\neffect = "x"\nstatus = "chosen"\nchosen = ["z"]\n',
            "'z' is not",
        ),
        ("consumers.toml", '[c]\nuses = ["nope"]\n', "capability 'nope'"),
        (
            "consumers.toml",
            '[c]\nuses = []\npins = [{ file = "f", key = "k" }]\n',
            "names no capability",
        ),
        ("consumers.toml", '[c]\nuses = []\npins = [{ file = "f" }]\n', "key"),
        (
            "consumers.toml",
            "[c]\nuses = []\n"
            'settings = [{ file = "f", key = "k", runtime = "x", setting = "s" }]\n',
            "declared runtime",
        ),
        ("models.toml", "[qwen\n", "models.toml"),
        (
            "consumers.toml",
            '[c]\nuses = []\nruns = [{ file = "f", key = "k" }]\n',
            "run 'k' names no script",
        ),
        ("runtimes.toml", "stray = 1\n", "runtimes.toml: 'stray' is not a table"),
        (
            "runtimes.toml",
            RUNTIMES.replace("shared = true", "shared = false"),
            "keep_alive needs shared = true",
        ),
        (
            "runtimes.toml",
            RUNTIMES.replace('keep_alive = "15m"', 'keep_alive = ""'),
            "non-empty string",
        ),
        (
            "runtimes.toml",
            RUNTIMES.replace('keep_alive = "15m"', "keep_alive = 15"),
            "non-empty string",
        ),
        (
            "runtimes.toml",
            RUNTIMES.replace('kind = "server"', 'kind = "command"'),
            "server runtime",
        ),
        ("capabilities.toml", 'stray = "x"\n', "capabilities.toml: 'stray' is not a table"),
    ],
)
def test_inconsistencies_are_named(tmp_path, name, text, message):
    with pytest.raises(catalog.Invalid, match=message):
        catalog.load(write(tmp_path, **{name: text}))


def test_missing_file_is_named(tmp_path):
    write(tmp_path)
    (tmp_path / "models.toml").unlink()
    with pytest.raises(catalog.Invalid, match="models.toml: missing"):
        catalog.load(tmp_path)


def test_weight_records_are_found_by_package(tmp_path):
    write(tmp_path, **{"models.toml": MODELS + 'weights = "pkg"\n'})
    (tmp_path / "weights" / "pkg.tsv").write_text("a\t1\tff\n", encoding="utf-8")
    assert catalog.load(tmp_path).weights["pkg"].name == "pkg.tsv"


def test_a_model_snapshot_follows_the_cache_and_the_pinned_revision(monkeypatch, tmp_path):
    model = catalog.Model("glm-ocr", "zai-org/GLM-OCR", "mlx-vlm", "hf", revision="abc")
    monkeypatch.setenv("HF_HUB_CACHE", str(tmp_path))
    assert model.snapshot() == tmp_path / "models--zai-org--GLM-OCR" / "snapshots" / "abc"
    with pytest.raises(catalog.Invalid, match="no revision"):
        catalog.Model("glm-ocr", "zai-org/GLM-OCR", "mlx-vlm", "hf").snapshot()
