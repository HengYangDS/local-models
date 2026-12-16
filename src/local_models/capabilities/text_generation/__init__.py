"""Text generation: answer, reason and write in Chinese and English; context length and speed."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    "smoke": Script("smoke.py", heavy=True),
    "long-context": Script("longctx_probe.py", heavy=True),
    # Samples a llama-server's resident size beside another ticket's run; it starts no model.
    "peak-rss": Script("peak_rss.py"),
}
