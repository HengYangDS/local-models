"""Text embedding: Chinese retrieval on hard sets, long-tail search and near synonyms."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    # The glmocr tool's Python has torch, transformers, numpy and huggingface_hub.
    "hard": Script("embed_hard.py", "glmocr", heavy=True),
}
