"""Video generation: a short clip with sound from a prompt, its time, memory and fidelity."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    # ltx-2-mlx's venv also has Pillow for the judge; the recognizer listens to the speech clip.
    "generate": Script("video_eval.py", "ltx-2-mlx", ("gen",), heavy=True),
    "judge": Script("video_eval.py", "ltx-2-mlx", ("judge",), heavy=True),
    "listen": Script("video_eval.py", "mlx-audio", ("listen",), heavy=True),
}
