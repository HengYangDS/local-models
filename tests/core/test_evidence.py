import io
import json
import math

import pytest

from local_models.core import evidence


def run(tmp_path):
    return evidence.Run("speech-recognition", "cer", "m", "r", {"fixture": "abc"}, tmp_path)


def test_write_records_its_header(tmp_path):
    out = io.StringIO()
    r = run(tmp_path)
    r.start(3, out)
    path = r.write({"cer": 0.05}, out)
    record = json.loads(path.read_text(encoding="utf-8"))
    assert record["capability"] == "speech-recognition" and record["cases"] == 3
    assert record["result"] == {"cer": 0.05} and record["inputs"] == {"fixture": "abc"}
    events = [json.loads(line)["event"] for line in out.getvalue().splitlines()]
    assert events == ["start", "wrote", "end"]


def test_empty_case_set_is_refused(tmp_path):
    with pytest.raises(evidence.Refused, match="no cases"):
        run(tmp_path).start(0, io.StringIO())


def test_nan_is_refused_and_nothing_is_written(tmp_path):
    r = run(tmp_path)
    r.start(1, io.StringIO())
    with pytest.raises(evidence.Refused, match=r"\.rows\[1\]\.score"):
        r.write({"rows": [{"score": 1.0}, {"score": math.nan}]}, io.StringIO())
    assert not list(tmp_path.iterdir())


def test_write_before_start_is_refused(tmp_path):
    with pytest.raises(evidence.Refused):
        run(tmp_path).write({}, io.StringIO())


def test_emit_defaults_to_stdout(capsys):
    evidence.emit("x", n=1)
    assert json.loads(capsys.readouterr().out) == {"event": "x", "n": 1}
