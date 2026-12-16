"""Compare GLM-OCR with the qwen4 vision model on the same degraded page photographs.

The nine variants, the prompt and the scoring come from `ocr_degraded.py`, unchanged, so the two
runs differ in the model alone. GLM-OCR loads from the Hugging Face cache through mlx-vlm; it is a
dedicated OCR model, and the question is whether it beats the general vision model on the hard
variants (blur 2.5, low resolution, the combined photograph) without losing the clean page.

Surveyed before writing (2026-12-12): tool-survey "GLM-OCR 与 Qwen4 的文档 OCR 对照评测" found no
installed skill, library skill or CLI covering a document-OCR comparison; nothing short of a run
answers the question.

Model work on the GPU, so it runs through the host ticket.
"""

import glob
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
from ocr_degraded import coverage, normalise, variants

from local_models.core.paths import BUILD, EVIDENCE

TRUTH = EVIDENCE / "loose" / "ocr-truth.txt"
OUT = EVIDENCE / "ocr-glm"
IMAGES = BUILD / "runtime" / "work" / "ocr-glm"
# GLM-OCR takes only the model's own task prompts (its README: "Prompt Limited"); a free-form
# instruction makes it emit EOS at once. "Text Recognition:" is the closest match to the qwen4
# run's whole-page transcription. Its page layout comes from the separate SDK pipeline, not from
# this model, so this compares recognizers, not page parsers.
PROMPT = "Text Recognition:"


def model_path() -> Path:
    """The cached GLM-OCR snapshot, refusing a cache without one."""
    hub = Path(os.environ.get("HF_HUB_CACHE") or Path.home() / ".cache/huggingface/hub")
    found = sorted(glob.glob(str(hub / "models--zai-org--GLM-OCR/snapshots/*")))
    if not found:
        raise SystemExit("zai-org/GLM-OCR is not in the Hugging Face cache")
    return Path(found[-1])


def main() -> None:
    import sys

    only = sys.argv[1] if len(sys.argv) > 1 else None
    from mlx_vlm import generate, load

    truth = normalise(TRUTH.read_text())
    print(
        json.dumps(
            {
                "event": "start",
                "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "truth_chars": len(truth),
                "model": str(model_path()),
            }
        ),
        flush=True,
    )
    model, processor = load(str(model_path()))
    # mlx-vlm's generate takes an already formatted prompt: only apply_chat_template inserts the
    # template's <|image|> marker, which GlmOcrProcessor then expands into the page's patch tokens.
    # Passing the bare task string tokenizes to four tokens and the image never reaches the model.
    from mlx_vlm.prompt_utils import apply_chat_template

    prompt = apply_chat_template(processor, model.config, PROMPT, num_images=1)
    IMAGES.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, image in variants(only):
        path = IMAGES / f"{name}.png"
        image.save(path, format="PNG")
        t0 = time.perf_counter()
        result = generate(
            model,
            processor,
            prompt,
            image=str(path),
            max_tokens=900,
            temperature=0.0,
            verbose=False,
        )
        seconds = time.perf_counter() - t0
        text = result.text.strip()
        got = normalise(text)
        missed = coverage(got, truth)
        row = {
            "variant": name,
            "seconds": round(seconds, 1),
            "chars_out": len(got),
            "truth_missed": missed,
            "char_accuracy": round(1 - missed / max(len(truth), 1), 3),
            "text": text,
        }
        rows.append(row)
        print(json.dumps({"event": "variant", **row}, ensure_ascii=False), flush=True)
    path = f"{OUT}-{time.strftime('%H%M%S', time.gmtime())}.out"
    with open(path, "w") as fh:
        json.dump({"truth_chars": len(truth), "rows": rows}, fh, ensure_ascii=False, indent=1)
    print(json.dumps({"event": "wrote", "path": path}), flush=True)
    print(
        json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )


if __name__ == "__main__":
    main()
