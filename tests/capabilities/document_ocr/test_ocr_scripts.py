"""The OCR scripts' shared pieces, loaded without PIL, mlx-vlm or a Hugging Face cache."""

import importlib.util
import sys
import types
from pathlib import Path

import pytest

from local_models.core import catalog, paths


def load(name, monkeypatch):
    for module in ("PIL", "PIL.Image", "PIL.ImageFilter"):
        monkeypatch.setitem(sys.modules, module, types.ModuleType(module))
    monkeypatch.setattr(sys.modules["PIL"], "Image", types.SimpleNamespace(), raising=False)
    monkeypatch.setattr(sys.modules["PIL"], "ImageFilter", types.SimpleNamespace(), raising=False)
    monkeypatch.setattr(sys, "path", list(sys.path))
    script = Path(paths.scripts("document-ocr")) / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"{name}_under_test", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_degraded_script_reads_its_truth_file_as_a_path(monkeypatch):
    module = load("ocr_degraded", monkeypatch)
    assert module.TRUTH == paths.LOOSE / "ocr-truth.txt"
    assert hasattr(module.TRUTH, "read_text")


def test_the_glm_script_uses_the_pinned_snapshot_and_refuses_a_missing_one(monkeypatch, tmp_path):
    module = load("ocr_glm", monkeypatch)
    model = catalog.Model("glm-ocr", "zai-org/GLM-OCR", "mlx-vlm", "hf", revision="abc")
    monkeypatch.setattr(
        catalog, "load", lambda: catalog.Catalog({}, {"glm-ocr": model}, {}, {}, {})
    )
    monkeypatch.setenv("HF_HUB_CACHE", str(tmp_path))
    expected = tmp_path / "models--zai-org--GLM-OCR" / "snapshots" / "abc"
    expected.mkdir(parents=True)
    assert module.model_path() == expected
    other = tmp_path / "other"
    monkeypatch.setenv("HF_HUB_CACHE", str(other))
    with pytest.raises(SystemExit, match="not in the Hugging Face cache"):
        module.model_path()
