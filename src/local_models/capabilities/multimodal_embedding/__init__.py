"""Multimodal embedding: one space for text, pictures and sound, searched across."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    "cross-modal": Script("mmembed_eval.py", "mmembed", heavy=True),
}
