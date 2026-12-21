"""mmembed_eval: the report names the model that ran, the event omits the per-clip rows, and
`--smoke` asks for two clips. Runs where numpy exists; skipped in the suite's own environment."""

import importlib
import json
import sys
import types

import pytest


def load(monkeypatch, tmp_path):
    pytest.importorskip("numpy")
    for name in (
        "mlx",
        "mlx.core",
        "mlx_audio",
        "mlx_audio.stt",
        "mlx_audio.stt.utils",
        "mlx_vlm",
        "mlx_vlm.embedding_loader",
        "mlx_vlm.utils",
        "PIL",
        "PIL.Image",
        "transformers",
    ):
        monkeypatch.setitem(sys.modules, name, types.ModuleType(name))
    sys.modules["mlx.core"].get_peak_memory = lambda: 0
    sys.modules["mlx_audio.stt.utils"].load_audio = lambda *a, **k: [0.0]
    sys.modules["mlx_vlm.utils"].get_model_path = lambda *a, **k: None
    sys.modules["mlx_vlm.embedding_loader"].load_embedding_model = lambda *a, **k: None
    for name in ("AutoFeatureExtractor", "AutoImageProcessor", "AutoTokenizer"):
        setattr(sys.modules["transformers"], name, None)
    monkeypatch.delitem(
        sys.modules,
        "local_models.capabilities.multimodal_embedding.scripts.mmembed_eval",
        raising=False,
    )
    module = importlib.import_module(
        "local_models.capabilities.multimodal_embedding.scripts.mmembed_eval"
    )
    monkeypatch.setattr(module, "OUT", str(tmp_path))

    asked = []

    class Embedder:
        def __init__(self, model):
            self.name, self.path, self.load_s, self.audio_tokens = model, f"/snap/{model}", 0.1, 1

        def audio(self, wavs):
            import numpy as np

            self.n = len(wavs)
            return np.eye(self.n)

        def text(self, texts, batch=16):
            import numpy as np

            return np.eye(self.n)[: len(texts)]

    monkeypatch.setattr(module, "Embedder", Embedder)

    def esc_cases(per_class):
        asked.append(per_class)
        return [
            {"path": f"{i}.wav", "category": c}
            for i, c in enumerate(["dog", "rain", "dog", "rain", "dog", "rain"])
        ]

    monkeypatch.setattr(module, "esc_cases", esc_cases)
    return module, asked


def run(module, tmp_path, monkeypatch, capsys, argv):
    monkeypatch.setattr(sys, "argv", ["mmembed_eval.py", *argv])
    module.main()
    report = json.loads(next(tmp_path.glob("mmembed-audio-*.out")).read_text())
    scored = next(
        json.loads(line) for line in capsys.readouterr().err.splitlines() if '"scored"' in line
    )
    return report, scored


def test_the_report_names_the_model_that_ran_and_the_event_omits_the_rows(
    monkeypatch, tmp_path, capsys
):
    module, asked = load(monkeypatch, tmp_path)
    report, scored = run(
        module,
        tmp_path,
        monkeypatch,
        capsys,
        ["--audio-only", "--per-class", "3", "--model", "custom/model"],
    )
    assert report["model"] == "custom/model" and scored["model"] == "custom/model"
    assert set(scored) == {"event"} | (set(report) - {"audio_rows"})
    assert "audio_rows" in report
    assert report["clips"] == 6 and asked == [3]


def test_smoke_asks_for_two_clips(monkeypatch, tmp_path, capsys):
    module, asked = load(monkeypatch, tmp_path)
    report, _ = run(module, tmp_path, monkeypatch, capsys, ["--audio-only", "--smoke"])
    assert report["clips"] == 2 and asked == [1]


def test_per_class_must_be_positive(monkeypatch, tmp_path):
    module, _ = load(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "argv", ["mmembed_eval.py", "--per-class", "0"])
    with pytest.raises(SystemExit) as error:
        module.main()
    assert error.value.code == 2
