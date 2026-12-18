"""The blink evaluation's doc extraction, leak filter and empty-set score, without semble."""

import importlib.util
import sys
import types
from pathlib import Path
from types import SimpleNamespace

from local_models.core import paths

SCRIPT = Path(paths.scripts("code-retrieval")) / "blink_eval.py"


def load(monkeypatch):
    semble = types.ModuleType("semble")
    stimulate = types.ModuleType("semble.index")
    stimulate.SembleIndex = object
    stypes = types.ModuleType("semble.types")
    stypes.ContentType = SimpleNamespace(CODE="code")
    monkeypatch.setitem(sys.modules, "semble", semble)
    monkeypatch.setitem(sys.modules, "semble.index", stimulate)
    monkeypatch.setitem(sys.modules, "semble.types", stypes)
    monkeypatch.setattr(sys, "path", list(sys.path))
    spec = importlib.util.spec_from_file_location("blink_eval_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_ts_defs_reads_a_single_line_jsdoc_and_the_closing_line(monkeypatch, tmp_path):
    ts = tmp_path / "a.ts"
    ts.write_text(
        "/** Returns the cached user from memory. */\n"
        "export function cachedUser() {}\n"
        "/**\n * First line of the description.\n"
        " * Last sentence on the closing line. */\n"
        "export const value = 1;\n",
        encoding="utf-8",
    )
    defs = load(monkeypatch).ts_defs(ts)
    texts = {name: text for name, _, text, _ in defs}
    assert texts["cachedUser"] == "Returns the cached user from memory."
    assert "Last sentence on the closing line." in texts["value"]


def test_gold_drops_a_docstring_that_names_an_identifier_with_punctuation(monkeypatch, tmp_path):
    src = tmp_path / "m.py"
    src.write_text(
        'def helper():\n    """Calls helper() to do the thing described here."""\n\n'
        'def clean():\n    """Returns the count of open files for the caller."""\n',
        encoding="utf-8",
    )
    chunk = SimpleNamespace(file_path="m.py", start_line=1, end_line=10)
    items, symbols = load(monkeypatch).gold(tmp_path, [chunk], 10)
    assert [query for query, _, _ in items] == ["Returns the count of open files for the caller."]
    assert [name for name, _, _ in symbols] == ["clean"]


def test_gold_checks_skip_names_only_below_the_root(monkeypatch, tmp_path):
    root = tmp_path / "build" / "checkout"
    root.mkdir(parents=True)
    src = root / "m.py"
    src.write_text(
        'def f():\n    """Describes the behaviour of the function in this file."""\n',
        encoding="utf-8",
    )
    chunk = SimpleNamespace(file_path="m.py", start_line=1, end_line=5)
    items, _ = load(monkeypatch).gold(root, [chunk], 10)
    assert len(items) == 1


def test_score_of_an_empty_query_set_has_no_metrics(monkeypatch):
    result = load(monkeypatch).score(None, [], None, True)
    assert result["n"] == 0
    assert result["hit1"] is None and result["mrr10"] is None
