import hashlib

import pytest

from local_models.core import weights


def package(tmp_path, content=b"abc"):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "w.bin").write_bytes(content)
    record = tmp_path / "pkg.tsv"
    digest = hashlib.sha256(b"abc").hexdigest()
    record.write_text(f"pkg/w.bin\t3\t{digest}\n", encoding="utf-8")
    return record


def test_matching_files_report_nothing(tmp_path):
    assert weights.differences(package(tmp_path), tmp_path) == []


def test_changed_and_missing_files_are_named(tmp_path):
    record = package(tmp_path, b"abd")
    assert weights.differences(record, tmp_path)[0].startswith("sha256 pkg/w.bin")
    (tmp_path / "pkg" / "w.bin").write_bytes(b"abcd")
    assert weights.differences(record, tmp_path)[0].startswith("size pkg/w.bin")
    (tmp_path / "pkg" / "w.bin").unlink()
    assert weights.differences(record, tmp_path) == ["missing pkg/w.bin"]


def test_malformed_records_are_refused(tmp_path):
    bad = tmp_path / "bad.tsv"
    bad.write_text("only-a-path\n", encoding="utf-8")
    with pytest.raises(ValueError, match="bad.tsv:1"):
        weights.read(bad)
    bad.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="empty"):
        weights.read(bad)
