"""Image generation: pictures from Chinese and English prompts, timed after one model load."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    "generate": Script("imggen.py", "mflux", heavy=True),
}
