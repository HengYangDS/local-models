"""Deterministic checks of the four smoke answers; a score is checks passed out of the total.

The checks read the saved answer text only: keyword checks for the MoE explanation and the
chart description, the units-digit claim about 3^100 for the math answer (3^100 = 81^25 ends in
1), and the `chunk` function executed in a child `python -I` for the code answer, where a guard
for `n <= 0` may return `[]` or raise its own `ValueError`. Markdown emphasis and LaTeX
braces are removed before a pattern is matched, and Markdown quote markers before code is read.
They are a rubric, not a human judgement.
"""

import json
import re
import subprocess
import sys
import tempfile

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
MARKUP = re.compile(r"\\boxed\{|[*${}]")
# A units-digit claim and its number; the numeral 一 is not read, because "为一个周期" would be.
# A number that is the base of a power (3^4, 3⁴) or the first item of a cycle list is no claim.
CLAIM = re.compile(
    r"(?:个位|末位)[^\d。\n]{0,6}?(?:是|为|＝|=|:|：)?\s*(\d+)"
    r"(?![\d^⁰¹²³⁴⁵⁶⁷⁸⁹]|\s*[,，、→]\s*\d\s*[,，、→])"
)
# A power of 3 with its exponent, or 2187 (3^7); the last one before a claim is its subject.
POWER = re.compile(r"3\s*(?:\^\s*(\d+)|([⁰¹²³⁴⁵⁶⁷⁸⁹]+)|的\s*第?\s*(\d+)\s*次)|(?<!\d)2187(?!\d)")
SUPERSCRIPT = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
VISION_PAIRS = (("文本", "0.82"), ("图像", "0.64"), ("音频", "0.41"), ("视频", "0.27"))
BARS = re.compile(
    r"(?<![\d.第])(?<!第\s)(?:4|四)\s*(?:根|个|条)"
    r"|(?:根|个|条)数?\s*(?:是|为|:|：)?\s*(?:4|四)(?!\d)"
    r"|数量\s*(?:是|为|:|：)?\s*(?:4|四)(?!\d)"
)
FENCE = re.compile(r"```[ \t]*[\w+-]*[ \t]*\n(.*?)```", re.S)
# Markdown quote markers at a line start, each indented at most three spaces as CommonMark
# allows; `>>>` is a doctest prompt and a deeper `>` is code, so neither is a quote.
QUOTE = re.compile(r"^(?:[ ]{0,3}>(?:[ \t]|$))+", re.M)
CODE_TESTS = (
    ("split", "chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]"),
    ("even", "chunk([1, 2, 3, 4], 2) == [[1, 2], [3, 4]]"),
    ("short", "chunk([1, 2, 3], 5) == [[1, 2, 3]]"),
    ("empty", "chunk([], 2) == []"),
    ("zero", "guarded(lambda: chunk([1, 2], 0))"),
    ("negative", "guarded(lambda: chunk([1, 2], -1))"),
)
MARK = "@@chunk-check@@"
CALL_LIMIT = 1.0  # seconds for the module and for each test call
# The child eval()s six fixed test expressions against the model's chunk function; the source is
# a local model's answer to a pure list function, in a child python -I in a temporary directory,
# with a time limit per call and for the whole child. `guarded` passes a call that returns [] or
# raises the function's own ValueError, not range()'s for a zero step, which an unguarded slice
# comprehension raises. Each result is printed on its own marked line as soon as it is known, so
# a later hang or a demo print cannot lose the results before it.
CODE_RUNNER = (
    "import json, signal, sys\n"
    "class Expired(BaseException):\n"
    "    pass\n"
    "def expire(*_):\n"
    "    raise Expired\n"
    "signal.signal(signal.SIGALRM, expire)\n"
    "def limited(call):\n"
    f"    signal.setitimer(signal.ITIMER_REAL, {CALL_LIMIT})\n"
    "    try:\n"
    "        return call()\n"
    "    finally:\n"
    "        signal.setitimer(signal.ITIMER_REAL, 0)\n"
    "def guarded(call):\n"
    "    try:\n"
    "        return call() == []\n"
    "    except ValueError as error:\n"
    "        return not str(error).startswith('range()')\n"
    "ns = {}\n"
    "source = sys.stdin.read()\n"
    "try:\n"
    "    limited(lambda: exec(source, ns))\n"
    "except BaseException:\n"
    "    pass\n"
    "chunk = ns.get('chunk')\n"
    f"names = {json.dumps([name for name, _ in CODE_TESTS])}\n"
    f"tests = {json.dumps([test for _, test in CODE_TESTS])}\n"
    "for name, test in zip(names, tests):\n"
    "    try:\n"
    "        ok = callable(chunk) and bool(\n"
    "            limited(lambda: eval(test, {'chunk': chunk, 'guarded': guarded}))\n"
    "        )\n"
    "    except BaseException:\n"
    "        ok = False\n"
    f"    print('\\n{MARK}' + json.dumps([name, ok]), flush=True)\n"
)
CODE_TIMEOUT = 20


def tally(checks: dict[str, bool]) -> dict:
    """A score record: passed out of total, with the checks that made it."""
    return {
        "passed": sum(1 for ok in checks.values() if ok),
        "total": len(checks),
        "checks": checks,
    }


def plain(content: str) -> str:
    return MARKUP.sub("", content)


def zh_short(content: str) -> dict[str, bool]:
    low = content.lower()
    return {
        "names_experts": "专家" in content or "expert" in low,
        "explains_sparsity": any(word in low for word in ZH_WORDS),
    }


def subject(lead: str) -> str | None:
    """The exponent of the last power of 3 in `lead` ("7" for 2187), or None when it has none."""
    powers = list(POWER.finditer(lead))
    if not powers:
        return None
    ascii_, raised, spoken = powers[-1].groups()
    return (ascii_ or spoken or (raised or "").translate(SUPERSCRIPT)) or "7"


def units_claims(text: str) -> list[tuple[str, str | None]]:
    """Each units-digit claim's number and its subject, read from the text before it since the
    claim before it or the start of its line, whichever is later."""
    claims, after = [], 0
    for match in CLAIM.finditer(text):
        lead = text[max(after, text.rfind("\n", 0, match.start()) + 1) : match.start()]
        claims.append((match.group(1), subject(lead)))
        after = match.end()
    return claims


def math(content: str) -> dict[str, bool]:
    claims = units_claims(plain(content))
    # A claim about 3^100 decides, then one about no named power; a check of 3^7 decides last.
    digits = (
        [digit for digit, power in claims if power == "100"]
        or [digit for digit, power in claims if power is None]
        or [digit for digit, _ in claims]
    )
    return {
        "3^7=2187": "2187" in content,
        "units_digit=1": bool(digits) and digits[-1] == "1",
    }


def extract_code(content: str) -> str | None:
    content = QUOTE.sub("", content)
    blocks = FENCE.findall(content)
    chunk_blocks = [block for block in blocks if "def chunk" in block]
    if chunk_blocks:
        return chunk_blocks[-1]
    if blocks:
        return blocks[-1]
    return content if "def chunk" in content else None


def marked(stdout) -> dict[str, bool]:
    """The results the runner printed on marked lines, from str or partial bytes output."""
    text = stdout.decode(errors="replace") if isinstance(stdout, bytes) else stdout or ""
    found = {}
    for line in text.splitlines():
        if line.startswith(MARK):
            try:
                name, ok = json.loads(line[len(MARK) :])
            except ValueError:
                continue
            found[name] = ok is True
    return found


def code(content: str) -> dict[str, bool]:
    names = [name for name, _ in CODE_TESTS]
    source = extract_code(content)
    if not source:
        return dict.fromkeys(names, False)
    with tempfile.TemporaryDirectory() as scratch:
        try:
            done = subprocess.run(
                [sys.executable, "-I", "-c", CODE_RUNNER],
                input=source,
                capture_output=True,
                text=True,
                timeout=CODE_TIMEOUT,
                cwd=scratch,
            )
            found = marked(done.stdout)
        except subprocess.TimeoutExpired as error:
            found = marked(error.stdout)
        except OSError:
            found = {}
    return {name: bool(found.get(name)) for name in names}


def first_values(content: str, label: str) -> list[str]:
    """The first decimal number after each mention of `label`, within twelve characters."""
    return re.findall(re.escape(label) + r"[^\d\n]{0,12}(\d+\.\d+)", content)


def vision(content: str) -> dict[str, bool]:
    text = plain(content)
    checks = {
        "title": "本地模型评测" in text and "视觉测试" in text,
        "bars_4": bool(BARS.search(text)),
    }
    for label, value in VISION_PAIRS:
        checks[f"{label}={value}"] = value in first_values(text, label)
    return checks


SCORERS = {"zh-short": zh_short, "math": math, "code": code, "vision": vision}
