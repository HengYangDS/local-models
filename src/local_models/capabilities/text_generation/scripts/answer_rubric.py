"""Deterministic checks of the four smoke answers; a score is checks passed out of the total.

The checks read the saved answer text only: keyword checks for the MoE explanation and the
chart description, a units-digit pattern for the math answer (3^100 = 81^25 ends in 1), and the
`chunk` function executed in a child `python -I` for the code answer, where a guard for `n <= 0`
may return `[]` or raise its own `ValueError`. They are a rubric, not a human judgement.
"""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ZH_WORDS = (
    "路由",
    "激活",
    "稀疏",
    "子集",
    "按需",
    "分配",
    "选择",
    "route",
    "activ",
    "sparse",
    "subset",
    "select",
)
# The digit only: the numeral 一 would match "为一个周期".
UNITS = re.compile(r"(?:个位|末位)[^\d。\n]{0,6}?(?:是|为|＝|=|:|：)?\s*1(?!\d)")
VISION_PAIRS = (("文本", "0.82"), ("图像", "0.64"), ("音频", "0.41"), ("视频", "0.27"))
BARS = re.compile(r"(?:4|四)\s*(?:根|个|条)|(?:根|个|条)数?\s*(?:是|为|:|：)?\s*(?:4|四)(?!\d)")
FENCE = re.compile(r"```[a-zA-Z]*\s*\n(.*?)```", re.S)
CODE_TESTS = (
    ("split", "chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]"),
    ("even", "chunk([1, 2, 3, 4], 2) == [[1, 2], [3, 4]]"),
    ("short", "chunk([1, 2, 3], 5) == [[1, 2, 3]]"),
    ("empty", "chunk([], 2) == []"),
    ("zero", "guarded(lambda: chunk([1, 2], 0))"),
    ("negative", "guarded(lambda: chunk([1, 2], -1))"),
)
# The child eval()s six fixed test expressions against the model's chunk function; the source is
# a local model's answer to a pure list function, in a child python -I with a timeout. `guarded`
# passes a call that returns [] or raises the function's own ValueError, not range()'s for a zero
# step, which an unguarded slice comprehension raises.
CODE_RUNNER = (
    "import json, sys\n"
    "ns = {}\n"
    "try:\n"
    "    exec(sys.stdin.read(), ns)\n"
    "except BaseException:\n"
    "    print('{}')\n"
    "    raise SystemExit(0)\n"
    f"names = {json.dumps([name for name, _ in CODE_TESTS])}\n"
    f"tests = {json.dumps([test for _, test in CODE_TESTS])}\n"
    "def guarded(call):\n"
    "    try:\n"
    "        return call() == []\n"
    "    except ValueError as error:\n"
    "        return not str(error).startswith('range()')\n"
    "out = {}\n"
    "for name, test in zip(names, tests):\n"
    "    try:\n"
    "        out[name] = bool(eval(test, {'chunk': ns.get('chunk'), 'guarded': guarded}))\n"
    "    except BaseException:\n"
    "        out[name] = False\n"
    "print(json.dumps(out))\n"
)
CODE_TIMEOUT = 20


def source_sha256() -> str:
    """sha256 of this rubric file, so a record binds the checks that scored it."""
    return hashlib.sha256(Path(__file__ or "").read_bytes()).hexdigest()


def tally(checks: dict[str, bool]) -> dict:
    """A score record: passed out of total, with the checks that made it."""
    return {
        "passed": sum(1 for ok in checks.values() if ok),
        "total": len(checks),
        "checks": checks,
    }


def zh_short(content: str) -> dict[str, bool]:
    low = content.lower()
    return {
        "names_experts": "专家" in content or "expert" in low,
        "explains_sparsity": any(word in low for word in ZH_WORDS),
    }


def math(content: str) -> dict[str, bool]:
    return {
        "3^7=2187": "2187" in content,
        "units_digit=1": bool(UNITS.search(content)),
    }


def extract_code(content: str) -> str | None:
    blocks = FENCE.findall(content)
    chunk_blocks = [block for block in blocks if "def chunk" in block]
    if chunk_blocks:
        return chunk_blocks[-1]
    if blocks:
        return blocks[-1]
    return content if "def chunk" in content else None


def code(content: str) -> dict[str, bool]:
    names = [name for name, _ in CODE_TESTS]
    source = extract_code(content)
    if not source:
        return {name: False for name in names}
    try:
        done = subprocess.run(
            [sys.executable, "-I", "-c", CODE_RUNNER],
            input=source,
            capture_output=True,
            text=True,
            timeout=CODE_TIMEOUT,
        )
        found = json.loads(done.stdout.strip().splitlines()[-1])
    except (subprocess.TimeoutExpired, OSError, ValueError, IndexError) as error:
        found = {"error": type(error).__name__}  # every check below reads False
    return {name: bool(found.get(name)) for name in names}


def near(content: str, label: str, value: str, window: int = 30) -> bool:
    start = 0
    while (index := content.find(label, start)) != -1:
        if value in content[max(0, index - window) : index + len(label) + window]:
            return True
        start = index + 1
    return False


def vision(content: str) -> dict[str, bool]:
    checks = {
        "title": "本地模型评测" in content and "视觉测试" in content,
        "bars_4": bool(BARS.search(content)),
    }
    for label, value in VISION_PAIRS:
        checks[f"{label}={value}"] = near(content, label, value)
    return checks


SCORERS = {"zh-short": zh_short, "math": math, "code": code, "vision": vision}
