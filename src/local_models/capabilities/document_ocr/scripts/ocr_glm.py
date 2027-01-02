"""Compare GLM-OCR with the qwen4 vision model on the same degraded page photographs.

The nine variants, the prompt and the scoring come from `ocr_degraded.py`, unchanged, so the two
runs differ in the model alone. GLM-OCR loads from the Hugging Face cache through mlx-vlm; it is a
dedicated OCR model, and the question is whether it beats the general vision model on the hard
variants (blur 2.5, low resolution, the combined photograph) without losing the clean page.

Surveyed before writing (2026-12-12): tool-survey "GLM-OCR 与 Qwen4 的文档 OCR 对照评测" found no
installed skill, library skill or CLI covering a document-OCR comparison; nothing short of a run
answers the question.

With --page PATH it reads one named page instead, such as a multi-column book page that has no
truth file: the same prompt, a higher token cap for a page that holds more text, and the reply
kept with its time and no score.

Usage: local-models eval document-ocr glm [VARIANT]
       local-models eval document-ocr glm --page PATH

Model work on the GPU, so it runs through the host ticket.
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
from ocr_degraded import normalise, score_reply, variants

from local_models.core import catalog, screen
from local_models.core.paths import BUILD, EVIDENCE

TRUTH = EVIDENCE / "loose" / "ocr-truth.txt"
OUT = EVIDENCE / "ocr-glm"
IMAGES = BUILD / "runtime" / "work" / "ocr-glm"
# GLM-OCR takes only the model's own task prompts (its README: "Prompt Limited"); a free-form
# instruction makes it emit EOS at once. "Text Recognition:" is the closest match to the qwen4
# run's whole-page transcription. Its page layout comes from the separate SDK pipeline, not from
# this model, so this compares recognizers, not page parsers.
PROMPT = "Text Recognition:"
MAX_TOKENS = 900
# A full page holds about ten times the text of the degraded page; 900 tokens could cut the reply.
PAGE_MAX_TOKENS = 2048


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ocr_glm", description=__doc__.splitlines()[0])
    p.add_argument("variant", nargs="?", help="one of the nine variants of the degraded page")
    p.add_argument("--page", help="any page image, read once with no scoring")
    return p


def model_path() -> Path:
    """The cached GLM-OCR snapshot the catalog pins, refusing a cache without one."""
    path = catalog.load().models["glm-ocr"].snapshot()
    if not path.is_dir():
        raise SystemExit(f"zai-org/GLM-OCR is not in the Hugging Face cache at {path}")
    return path


def main() -> None:
    args = parser().parse_args()
    if args.page is not None and args.variant is not None:
        parser().error("give either a variant name or --page, not both")
    page = Path(args.page) if args.page is not None else None
    if page is not None and not page.is_file():
        parser().error(f"--page: {args.page!r} is not a file")
    jobs: list[tuple[str, Path]] = []
    truth = None
    if page is not None:
        jobs.append((page.stem, page))
        max_tokens = PAGE_MAX_TOKENS
    else:
        chosen = variants(args.variant)  # refuses an unknown variant before the model loads
        truth = normalise(TRUTH.read_text())
        max_tokens = MAX_TOKENS
    from mlx_vlm import generate, load

    if page is None:
        screen.event("start", truth_chars=len(truth), model=str(model_path()))
    else:
        screen.event("start", page=str(page), model=str(model_path()))
    model, processor = load(str(model_path()))
    # mlx-vlm's generate takes an already formatted prompt: only apply_chat_template inserts the
    # template's <|image|> marker, which GlmOcrProcessor then expands into the page's patch tokens.
    # Passing the bare task string tokenizes to four tokens and the image never reaches the model.
    from mlx_vlm.prompt_utils import apply_chat_template

    prompt = apply_chat_template(processor, model.config, PROMPT, num_images=1)
    if page is None:
        IMAGES.mkdir(parents=True, exist_ok=True)
        for name, image in chosen:
            path = IMAGES / f"{name}.png"
            image.save(path, format="PNG")
            jobs.append((name, path))
    stamp = time.strftime("%H%M%S", time.gmtime())
    rows_path = f"{OUT}-{stamp}.rows.jsonl"
    rows = []
    try:
        for name, path in jobs:
            t0 = time.perf_counter()
            result = generate(
                model,
                processor,
                prompt,
                image=str(path),
                max_tokens=max_tokens,
                temperature=0.0,
                verbose=False,
            )
            seconds = time.perf_counter() - t0
            if page is None:
                row = {
                    "variant": name,
                    "seconds": round(seconds, 1),
                    **score_reply({"response": result.text}, truth),
                }
            else:
                row = {
                    "page": str(page),
                    "seconds": round(seconds, 1),
                    "chars": len(result.text),
                    "finish_reason": getattr(result, "finish_reason", None),
                    "text": result.text,
                }
            with open(rows_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            rows.append(row)
            screen.event("page" if page is not None else "variant", **row)
    finally:
        path = f"{OUT}-{stamp}.out"
        report = {"rows": rows}
        if page is None:
            report = {"truth_chars": len(truth), **report}
        else:
            report = {"page": str(page), "max_tokens": max_tokens, **report}
        with open(path, "w") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=1)
        screen.event("wrote", path=path)
    if truth is not None and not any(r.get("char_accuracy") is not None for r in rows):
        raise SystemExit(f"no variant produced a scorable reply; see {path}")
    screen.event("end")


if __name__ == "__main__":
    main()
