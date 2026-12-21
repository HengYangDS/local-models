"""Shared test helpers."""

import json

import pytest


@pytest.fixture
def logged(capsys):
    """Read the stderr log records as text lines; standard output must have stayed empty."""

    def read():
        out, err = capsys.readouterr()
        assert out == ""
        return "\n".join(json.loads(line).get("message", "") for line in err.splitlines())

    return read
