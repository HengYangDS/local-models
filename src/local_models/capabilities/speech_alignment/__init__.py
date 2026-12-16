"""Speech alignment: where each written unit starts in a recording, for subtitles."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    "synthetic": Script("align_eval.py", "mlx-audio", heavy=True),
    "onsets": Script("align_onsets.py", "mlx-audio"),
    "real": Script("align_real.py", "mlx-audio", heavy=True),
    "real-positional": Script("align_real2.py", "mlx-audio", heavy=True),
    "chunked": Script("align_chunked.py", "mlx-audio", heavy=True),
    "noisy": Script("align_noisy.py", "mlx-audio", heavy=True),
}
