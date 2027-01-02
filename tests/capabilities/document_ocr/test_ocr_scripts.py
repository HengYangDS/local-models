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


def fake_mlx_vlm(monkeypatch, reply="page text", loads=None):
    calls = []
    loads = loads if loads is not None else []

    def generate(model, processor, prompt, **kwargs):
        calls.append({"prompt": prompt, **kwargs})
        return types.SimpleNamespace(text=reply, finish_reason="stop")

    def load(path):
        loads.append(path)
        return types.SimpleNamespace(config=object()), "processor"

    mlx_vlm = types.ModuleType("mlx_vlm")
    mlx_vlm.generate = generate
    mlx_vlm.load = load
    prompt_utils = types.ModuleType("mlx_vlm.prompt_utils")
    prompt_utils.apply_chat_template = lambda processor, config, prompt, num_images: prompt
    monkeypatch.setitem(sys.modules, "mlx_vlm", mlx_vlm)
    monkeypatch.setitem(sys.modules, "mlx_vlm.prompt_utils", prompt_utils)
    return calls


def test_the_glm_page_option_reads_one_page_without_truth(monkeypatch, tmp_path):
    module = load("ocr_glm", monkeypatch)
    calls = fake_mlx_vlm(monkeypatch, reply="第一栏 floor 12")
    page = tmp_path / "book-p2.png"
    page.write_bytes(b"png")
    module.OUT = tmp_path / "ocr-glm"
    module.TRUTH = tmp_path / "no-truth.txt"  # a page run must not read it
    module.model_path = lambda: tmp_path
    events = []
    monkeypatch.setattr(
        module.screen, "event", lambda name, **fields: events.append((name, fields))
    )
    monkeypatch.setattr(sys, "argv", ["ocr_glm.py", "--page", str(page)])
    module.main()
    assert len(calls) == 1
    assert calls[0]["image"] == str(page)
    assert calls[0]["max_tokens"] == module.PAGE_MAX_TOKENS > module.MAX_TOKENS
    assert calls[0]["prompt"] == module.PROMPT
    assert calls[0]["temperature"] == 0.0
    out = tmp_path / "ocr-glm"
    written = sorted(tmp_path.glob("ocr-glm-*.out"))
    assert len(written) == 1 and written[0].stem.startswith(out.name)
    report = __import__("json").loads(written[0].read_text())
    assert report["page"] == str(page)
    assert report["max_tokens"] == module.PAGE_MAX_TOKENS
    row = report["rows"][0]
    assert row["text"] == "第一栏 floor 12"
    assert row["chars"] == len("第一栏 floor 12")
    assert row["finish_reason"] == "stop"
    assert "char_accuracy" not in row
    assert "truth_chars" not in report
    rows = [p for p in tmp_path.glob("ocr-glm-*.rows.jsonl")]
    assert len(rows) == 1
    assert [__import__("json").loads(line) for line in rows[0].read_text().splitlines()] == [row]
    assert ("start", {"page": str(page), "model": str(tmp_path)}) in events
    assert ("page", row) in events


def test_the_glm_page_option_refuses_before_the_model_loads(monkeypatch, tmp_path):
    module = load("ocr_glm", monkeypatch)
    loads = []
    calls = fake_mlx_vlm(monkeypatch, loads=loads)
    module.model_path = lambda: loads.append("model_path") or tmp_path
    monkeypatch.setattr(module.screen, "event", lambda name, **fields: None)
    monkeypatch.setattr(sys, "argv", ["ocr_glm.py", "--page", str(tmp_path / "missing.png")])
    with pytest.raises(SystemExit) as refused:
        module.main()
    assert refused.value.code == 2
    page = tmp_path / "book-p2.png"
    page.write_bytes(b"png")
    monkeypatch.setattr(sys, "argv", ["ocr_glm.py", "clean", "--page", str(page)])
    with pytest.raises(SystemExit) as both:
        module.main()
    assert both.value.code == 2
    assert calls == []
    assert loads == []
    assert not list(tmp_path.glob("ocr-glm-*.out"))
