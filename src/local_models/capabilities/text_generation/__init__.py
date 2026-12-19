"""Text generation: answer, reason and write in Chinese and English; context length and speed."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    "smoke": Script("smoke.py", heavy=True),
    # Starts llama-server on one llama-cpp package from the catalog and measures four prompts.
    "llama-smoke": Script("llama_smoke.py", heavy=True),
    # Needle prompts through llama-server on one llama-cpp package at a long context.
    "llama-long-context": Script("llama_longctx.py", heavy=True),
    # The math question at each level of the chat template's thinking switch, via llama-server.
    "llama-reasoning": Script("llama_reasoning.py", heavy=True),
    # The four smoke answers scored deterministically for each named ollama: or llama: target.
    "answer-score": Script("answer_score.py", heavy=True),
    "long-context": Script("longctx_probe.py", heavy=True),
    # Samples a llama-server's resident size beside another ticket's run; it starts no model.
    "peak-rss": Script("peak_rss.py"),
}
