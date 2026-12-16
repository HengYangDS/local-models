"""Music generation: a full song with sung lyrics, its speed, and whether it sings the words."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    # Three steps, three interpreters: ACE-Step generates, the recognizer transcribes, pinyin rates.
    "generate": Script("music_eval.py", "ace-step", ("gen",), heavy=True),
    "transcribe": Script("music_eval.py", "mlx-audio", ("transcribe",), heavy=True),
    "rate": Script("music_eval.py", "pypinyin", ("rate",)),
}
