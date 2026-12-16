"""Document OCR: a page photographed rather than scanned, and the full layout pipeline."""

from local_models.capabilities.document_ocr import pipeline
from local_models.core.evaluations import Module, Script

EVALUATIONS = {
    # The vision model through Ollama; the script itself needs Pillow, which mlx-vlm's Python has.
    "degraded": Script("ocr_degraded.py", "mlx-vlm", heavy=True),
    "glm": Script("ocr_glm.py", "mlx-vlm", heavy=True),
    "pipeline": Module(pipeline, heavy=True),
    "reorder": Script("reorder_regions.py"),
}
