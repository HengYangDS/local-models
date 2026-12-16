"""Instruction extraction: is a person's message a lasting instruction, and what is its reading.

`judge.py` is the sidecar symphron runs by file path with the system's Python 3.14, so it imports
the standard library only. The other modules build evaluation sets, judge and score them, and
render the proposals a person reviews.
"""

from local_models.capabilities.instruction_extraction import (
    eval_set,
    judge_items,
    live_replay,
    project_items,
    proposals,
    render_cards,
    score,
    symphron_samples,
)

# judge_items and live_replay call the model; live_replay also replays symphron's own code.
judge_items.HEAVY = True
live_replay.HEAVY = True

EVALUATIONS = {
    "samples": symphron_samples,
    "eval-set": eval_set,
    "project": project_items,
    "judge": judge_items,
    "score": score,
    "proposals": proposals,
    "cards": render_cards,
    "live-replay": live_replay,
}
