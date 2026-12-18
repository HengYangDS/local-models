"""Measure how far document OCR falls when the page is a photograph instead of a clean scan.

The report's OCR number is 100% character match on a clean 1240x1600 page. Every real document
that reaches this machine comes from a phone: tilted a few degrees, unevenly lit, slightly out
of focus, recompressed. This run keeps the page and the model and changes only the photograph.

Nine variants of the same page, each fed to the same model with the same prompt as the clean
run, scored by character edit distance against the page's own text:

- clean: the control, which should reproduce the earlier 100%.
- tilt 3 and 7 degrees: the page rotated inside the frame.
- perspective: the page seen from one side, as when the phone is not held square.
- shadow: a light gradient across the page, as from a hand or a window.
- blur 1.2 and 2.5 pixels: a hand that moved.
- lowres: downscaled to 700 px wide and back, so the glyphs are few pixels tall.
- photo: blur, shadow, downscale and JPEG at quality 60 together -- the ordinary case.

OCR runs through the local Ollama server's qwen4 model, the same one the clean number came from.

Model work on the GPU, so it runs through the host ticket.

Surveyed before writing (2026-12-11): tool-survey
"文档 OCR 在拍摄退化下的准确率评测（倾斜、阴影、模糊）"
found no installed skill, library skill or CLI covering it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import base64
import io
import json
import time
import urllib.request

from PIL import Image, ImageFilter

from local_models.core.paths import LOOSE, evidence

PAGE = str(LOOSE / "ocr-page.png")
TRUTH = LOOSE / "ocr-truth.txt"
OUT = evidence("ocr-degraded")
BASE = "http://127.0.0.1:11434"
MODEL = "qwen4:35b-a3b-q4_K_M"
PROMPT = (
    "把这张文档图片转成 Markdown。忠实保留标题、正文段落、表格（用 Markdown 表格）和公式。"
    "不要解释，只输出转换结果。"
)


def normalise(text: str) -> str:
    """Letters, digits and CJK only: spacing and punctuation are not the thing being measured."""
    return "".join(ch for ch in text if ch.isalnum())


def coverage(output: str, truth: str) -> int:
    """How many of the truth's characters the output reproduces, extra output not counted.

    The page carries a title and two captions that the truth file does not, so a plain edit
    distance charges them as insertions and reports 72% for a perfect reading. Here a character
    the output adds costs nothing; only letting a truth character go wrong or missing does.
    """
    previous = list(range(len(truth) + 1))  # cost of matching the first j truth chars
    for ch in output:
        current = [0]  # an output character that matches nothing costs nothing
        for j, want in enumerate(truth, 1):
            current.append(
                min(
                    current[j - 1] + 1,  # truth char dropped
                    previous[j] + 0,  # output char skipped (free)
                    previous[j - 1] + (ch != want),
                )
            )  # substitute or match
        previous = current
    return previous[-1]


def tilt(image: Image.Image, degrees: float) -> Image.Image:
    return image.rotate(degrees, resample=Image.BICUBIC, expand=True, fillcolor=(255, 255, 255))


def _solve(matrix: list[list[float]], vector: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting: PIL needs the eight perspective coefficients."""
    n = len(vector)
    a = [row[:] + [vector[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        a[col], a[pivot] = a[pivot], a[col]
        if abs(a[col][col]) < 1e-12:
            raise ValueError("singular system")
        for r in range(n):
            if r == col:
                continue
            factor = a[r][col] / a[col][col]
            for c in range(col, n + 1):
                a[r][c] -= factor * a[col][c]
    return [a[i][n] / a[i][i] for i in range(n)]


def perspective_corners(
    w: int, h: int, shrink: float = 0.05, drop: float = 0.06
) -> list[tuple[int, int]]:
    """Where the page's four corners land in the output: the top edge pulled in and down."""
    dx, dy = int(w * shrink), int(h * drop)
    return [(dx, dy), (w - dx, dy), (w, h), (0, h)]


def perspective(image: Image.Image, shrink: float = 0.05, drop: float = 0.06) -> Image.Image:
    """A photograph taken off-square: the far edge of the page is narrower and lower.

    PIL's QUAD argument names the *source* corners, which is why the first attempt came out
    rotated a quarter turn. Here the eight coefficients map the output rectangle onto a
    trapezoid inside the page, which is what a camera at an angle actually does.
    """
    w, h = image.size
    # Output positions where the page's four source corners land: a trapezoid, top inside.
    source = [(0, 0), (w, 0), (w, h), (0, h)]
    target = perspective_corners(w, h, shrink, drop)
    matrix, vector = [], []
    for (sx, sy), (tx, ty) in zip(source, target, strict=False):
        matrix.append([tx, ty, 1, 0, 0, 0, -sx * tx, -sx * ty])
        matrix.append([0, 0, 0, tx, ty, 1, -sy * tx, -sy * ty])
        vector.extend([sx, sy])
    # transform() reads output -> input, so the solved coefficients are exactly this mapping.
    coefficients = _solve(matrix, vector)
    return image.transform(
        (w, h), Image.PERSPECTIVE, coefficients, resample=Image.BICUBIC, fillcolor=(255, 255, 255)
    )


def shadow(image: Image.Image) -> Image.Image:
    """A gradient across the page, darkest at the top-left corner."""
    w, h = image.size
    mask = Image.new("L", (w, h))
    pixels = mask.load()
    for y in range(h):
        for x in range(0, w, 8):
            v = 255 - int(70 * (1 - (x / w) * 0.5 - (y / h) * 0.5))
            for dx in range(8):
                if x + dx < w:
                    pixels[x + dx, y] = v
    dark = Image.new("RGB", (w, h), (0, 0, 0))
    lit = Image.composite(image, dark, mask)
    return Image.blend(image, lit, 0.85)


def jpeg(image: Image.Image, quality: int = 60) -> Image.Image:
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=quality)
    buffer.seek(0)
    return Image.open(buffer).convert("RGB")


def lowres(image: Image.Image, width: int = 700) -> Image.Image:
    w, h = image.size
    small = image.resize((width, int(h * width / w)), Image.LANCZOS)
    return small.resize((w, h), Image.LANCZOS)


VARIANTS = (
    "clean",
    "tilt3",
    "tilt7",
    "perspective",
    "shadow",
    "blur1.2",
    "blur2.5",
    "lowres700",
    "photo",
)


def variants(only: str | None = None) -> list[tuple[str, Image.Image]]:
    if only is not None and only not in VARIANTS:
        raise SystemExit(f"unknown variant {only!r}; choose from: {', '.join(VARIANTS)}")
    page = Image.open(PAGE).convert("RGB")
    out = [
        ("clean", page),
        ("tilt3", tilt(page, 3)),
        ("tilt7", tilt(page, 7)),
        ("perspective", perspective(page)),
        ("shadow", shadow(page)),
        ("blur1.2", page.filter(ImageFilter.GaussianBlur(1.2))),
        ("blur2.5", page.filter(ImageFilter.GaussianBlur(2.5))),
        ("lowres700", lowres(page)),
        ("photo", jpeg(lowres(shadow(page.filter(ImageFilter.GaussianBlur(1.0)))), 60)),
    ]
    return [pair for pair in out if only is None or pair[0] == only]


def score_reply(reply: dict, truth: str) -> dict:
    """The scored fields of one reply. A truncated or empty reply is not an OCR misreading."""
    text = (reply.get("response") or "").strip()
    done = reply.get("done_reason")
    if not text:
        return {
            "done_reason": done,
            "status": "empty",
            "text": text,
            "chars_out": 0,
            "char_accuracy": None,
        }
    if done == "length":
        return {
            "done_reason": done,
            "status": "truncated",
            "text": text,
            "chars_out": len(normalise(text)),
            "char_accuracy": None,
        }
    got = normalise(text)
    missed = coverage(got, truth)
    return {
        "done_reason": done,
        "status": "ok",
        "text": text,
        "chars_out": len(got),
        "truth_missed": missed,
        "char_accuracy": round(1 - missed / max(len(truth), 1), 3),
    }


def ocr(image: Image.Image) -> tuple[dict, float]:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    body = {
        "model": MODEL,
        "prompt": PROMPT,
        "images": [base64.b64encode(buffer.getvalue()).decode()],
        "stream": False,
        "think": False,
        "options": {"temperature": 0, "num_predict": 900, "num_ctx": 8192},
    }
    request = urllib.request.Request(
        BASE + "/api/generate",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.perf_counter()
    reply = json.load(urllib.request.urlopen(request, timeout=900))
    return reply, time.perf_counter() - t0


def main() -> None:
    only = sys.argv[1] if len(sys.argv) > 1 else None
    chosen = variants(only)  # refuses an unknown variant before anything is written
    truth = normalise(TRUTH.read_text())
    print(
        json.dumps(
            {
                "event": "start",
                "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "truth_chars": len(truth),
            }
        ),
        flush=True,
    )
    stamp = time.strftime("%H%M%S", time.gmtime())
    rows_path = f"{OUT}-{stamp}.rows.jsonl"
    rows = []
    try:
        for name, image in chosen:
            try:
                reply, seconds = ocr(image)
                row = {"variant": name, "seconds": round(seconds, 1), **score_reply(reply, truth)}
            except Exception as error:
                row = {
                    "variant": name,
                    "status": "error",
                    "error": f"{type(error).__name__}: {error}",
                    "char_accuracy": None,
                }
            with open(rows_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            rows.append(row)
            print(json.dumps({"event": "variant", **row}, ensure_ascii=False), flush=True)
    finally:
        path = f"{OUT}-{stamp}.out"
        with open(path, "w") as fh:
            json.dump({"truth_chars": len(truth), "rows": rows}, fh, ensure_ascii=False, indent=1)
        print(json.dumps({"event": "wrote", "path": path}), flush=True)
    if not any(r.get("char_accuracy") is not None for r in rows):
        raise SystemExit(f"no variant produced a scorable reply; see {path}")
    print(
        json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )


if __name__ == "__main__":
    main()
