"""Code retrieval: find a function by what it does, in this and other checkouts."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    "blink": Script("blink_eval.py", "semble"),
}
