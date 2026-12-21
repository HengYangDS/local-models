"""The presentation logger: JSON lines or a human line on standard error, nothing on stdout."""

import json
import logging

from local_models.core import screen


def lines(capsys):
    return capsys.readouterr().err.splitlines()


def test_event_is_one_json_object_per_line_on_a_non_terminal(capsys):
    screen.event("scored", n=3, path="/tmp/report.json")
    captured = capsys.readouterr()
    assert captured.out == ""
    [line] = captured.err.splitlines()
    record = json.loads(line)
    assert list(record) == ["time", "level", "event", "n", "path"]
    assert record["level"] == "info"
    assert record["event"] == "scored"
    assert record["n"] == 3 and record["path"] == "/tmp/report.json"
    assert record["time"].endswith("Z")


def test_message_records_carry_level_and_message(capsys):
    screen.info("loaded in 2s")
    screen.warn("stopped at the memory line")
    screen.error("model call failed")
    records = [json.loads(line) for line in lines(capsys)]
    assert [(r["level"], r["message"]) for r in records] == [
        ("info", "loaded in 2s"),
        ("warn", "stopped at the memory line"),
        ("error", "model call failed"),
    ]


def test_human_format_is_the_message_or_event_line(capsys, monkeypatch):
    monkeypatch.setenv("LOG_FORMAT", "human")
    screen.info("loaded in 2s")
    screen.error("model call failed")
    screen.event("wrote", path="/tmp/report.json", n=2)
    assert lines(capsys) == [
        "loaded in 2s",
        "error: model call failed",
        "wrote path=/tmp/report.json n=2",
    ]


def test_debug_is_enabled_by_the_caller(capsys, monkeypatch):
    monkeypatch.delenv("LOG_LEVEL", raising=False)
    screen.debug("detail")
    assert lines(capsys) == []
    monkeypatch.setenv("LOG_LEVEL", "debug")
    screen.debug("detail")
    assert json.loads(lines(capsys)[0])["message"] == "detail"


def test_records_go_through_the_logging_module(capsys):
    logger = logging.getLogger(screen.LOGGER)
    assert any(isinstance(handler, screen._Stderr) for handler in logger.handlers)
    assert logger.propagate is False
    screen.info("one")
    assert sum(isinstance(h, screen._Stderr) for h in logger.handlers) == 1
    assert json.loads(lines(capsys)[0])["message"] == "one"
