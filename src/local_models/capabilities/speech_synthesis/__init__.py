"""Speech synthesis: Chinese speech from text, read back by the recognizer."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    "round-trip": Script("audio_eval.py", "mlx-audio", heavy=True),
}
