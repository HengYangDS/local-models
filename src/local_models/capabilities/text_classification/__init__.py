"""Text classification: route a Chinese message to an intent, or to how urgent it is."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    "intent": Script("qwen4_intent.py", heavy=True),
    "urgency": Script("qwen4_urgent3.py", heavy=True),
    "intent-laya": Script("laya_zh_eval_desc.py", "laya-apple", heavy=True),
    "urgency-laya": Script("laya_zh_urgent3.py", "laya-apple", heavy=True),
}
