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
    assert set(scored) == {"time", "level", "event"} | (set(report) - {"audio_rows"})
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


def zh_load(monkeypatch, tmp_path, names, zh_names):
    """The module with a fake Embedder that maps an image and its captions to the same vector."""
    module, _ = load(monkeypatch, tmp_path)
    import numpy as np

    dim = 8
    calls = []

    def vec(name):
        v = np.zeros(dim)
        v[int(name[1:-4])] = 1.0
        return v

    class Embedder:
        def __init__(self, model):
            self.name, self.path, self.load_s, self.audio_tokens = model, f"/snap/{model}", 0.1, 1
            self.image_tokens = [4]

        def audio(self, wavs):
            return np.eye(dim)[: len(wavs)]

        def image(self, images):
            return np.stack([vec(name) for name in images])

        def text(self, texts, batch=16):
            calls.append(list(texts))
            out = []
            for text in texts:
                body = text
                for prefix in (module.DOC_PREFIX, module.QUERY_PREFIX):
                    if text.startswith(prefix):
                        body = text[len(prefix) :]
                head = body.split(" ")[0]
                known = head in names and body.startswith(head + " ")
                out.append(vec(head) if known else np.zeros(dim))
            return np.stack(out)

    monkeypatch.setattr(module, "Embedder", Embedder)
    monkeypatch.setattr(
        module,
        "esc_cases",
        lambda per_class: [
            {"path": f"{i}.wav", "category": c}
            for i, c in enumerate(["dog", "rain", "dog", "rain", "dog", "rain"])
        ],
    )
    monkeypatch.setattr(
        module,
        "flickr_cases",
        lambda limit: [
            {"image": n, "captions": [f"{n} en one", f"{n} en two"], "name": n} for n in names
        ],
    )
    fixture = {
        "images": [{"name": n, "captions": [f"{n} 中文一", f"{n} 中文二"]} for n in zh_names]
    }
    monkeypatch.setattr(module.fixtures, "load", lambda name: fixture)
    module.calls = calls
    return module


NAMES = ["i0.jpg", "i1.jpg", "i2.jpg", "i3.jpg", "i4.jpg"]


def test_zh_captions_score_the_fixture_images_and_their_english_captions(
    monkeypatch, tmp_path, capsys
):
    module = zh_load(monkeypatch, tmp_path, NAMES, NAMES[:3])
    monkeypatch.setattr(sys, "argv", ["mmembed_eval.py", "--zh-captions", "--per-class", "3"])
    module.main()
    report = json.loads(next(tmp_path.glob("mmembed-*.out")).read_text())
    wanted = {"n": 3, "recall@1": 1.0, "recall@5": 1.0, "median_rank": 1}
    assert report["image_zh"] == {"images": 3, "captions": 6, **wanted}
    assert report["image_en_same_images"] == {"images": 3, "captions": 6, **wanted}
    assert report["image"]["n"] == 5
    zh_calls = [
        call
        for call in module.calls
        if any(t.startswith(module.DOC_PREFIX + "i") and "中文" in t for t in call)
    ]
    assert zh_calls == [
        [module.DOC_PREFIX + f"i{k}.jpg 中文{c}" for k in range(3) for c in ("一", "二")]
    ]


def test_the_default_report_has_no_chinese_rows(monkeypatch, tmp_path, capsys):
    module = zh_load(monkeypatch, tmp_path, NAMES, NAMES[:3])
    monkeypatch.setattr(sys, "argv", ["mmembed_eval.py", "--per-class", "3"])
    module.main()
    report = json.loads(next(tmp_path.glob("mmembed-*.out")).read_text())
    assert "image_zh" not in report and "image_en_same_images" not in report


def test_zh_captions_refuse_a_run_with_no_fixture_image(monkeypatch, tmp_path):
    module = zh_load(monkeypatch, tmp_path, NAMES, [])
    monkeypatch.setattr(sys, "argv", ["mmembed_eval.py", "--zh-captions", "--per-class", "3"])
    with pytest.raises(SystemExit) as error:
        module.main()
    assert error.value.code == 2
