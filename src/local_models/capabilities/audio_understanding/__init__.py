"""Audio understanding: what a sound is, what emotion a voice carries, what was said."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    "tasks": Script("audio_understanding.py", "mlx-audio", heavy=True),
    "report": Script("audio_analysis.py"),
    "emotion-control": Script("audio_emotion_control.py", "mlx-audio", heavy=True),
    "emotion-zh": Script("audio_emotion_zh.py", "mlx-audio", heavy=True),
    "sound-zh": Script("audio_zh_sound.py", "mlx-audio", heavy=True),
}
