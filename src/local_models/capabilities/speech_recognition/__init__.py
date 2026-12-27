"""Speech recognition: Chinese character error rate on human speech, clean and under noise."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    "cer": Script("asr_zh.py", "mlx-audio", heavy=True),
    "cer-report": Script("asr_zh_analysis.py"),
    "noise": Script("asr_noise.py", "mlx-audio", heavy=True),
    "noise-report": Script("asr_noise_analysis.py"),
    "synth-noise": Script("asr_synth_noise.py", "mlx-audio", heavy=True),
    # Prints its own examples of folding Chinese numerals to digits.
    "numbers": Script("asr_zh_numbers.py"),
}
