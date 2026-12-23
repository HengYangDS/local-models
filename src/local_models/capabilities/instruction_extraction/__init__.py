"""Instruction extraction: is a person's message a lasting instruction, and what is its reading.

`judge.py` is the sidecar a caller runs by file path with the system's Python 3.14, so it imports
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
from local_models.core.evaluations import Module

EVALUATIONS = {
    "samples": Module(symphron_samples),
    "eval-set": Module(eval_set),
    "project": Module(project_items),
    # judge and live-replay call the model; live-replay also replays symphron's own code.
    "judge": Module(judge_items, heavy=True),
    "score": Module(score),
    "proposals": Module(proposals),
    "cards": Module(render_cards),
    "live-replay": Module(live_replay, heavy=True),
}
