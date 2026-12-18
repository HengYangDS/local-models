"""The deterministic checks of the four smoke answers."""

import pytest

from local_models.capabilities.text_generation.scripts import (
    answer_rubric,
    llama_longctx,
)

harness = llama_longctx.harness


def test_zh_short_needs_an_expert_word_and_a_sparsity_word():
    good = answer_rubric.zh_short("混合专家模型是稀疏激活的，每个词只路由到少数专家子集。")
    assert good == {"names_experts": True, "explains_sparsity": True}
    bad = answer_rubric.zh_short("这是一个很强的模型。")
    assert bad == {"names_experts": False, "explains_sparsity": False}


@pytest.mark.parametrize(
    "text",
    [
        "3 的 7 次方是 2187，3 的 100 次方的个位数字是 1。",
        "3^7=2187，末位为1",
        # The two Qwen4 answers of 2026-12-19, cut to their conclusions.
        "所以 **3⁷ = 2187**。余数为 0，说明 3¹⁰⁰ 对应周期中的第 4 个位置，即个位为 **1**。",
        "所以 **3⁷ = 2187**。$$\\boxed{3^{100} \\text{ 的个位数字是 } 1}$$",
    ],
)
def test_math_needs_2187_and_a_units_digit_of_one(text):
    assert answer_rubric.math(text) == {"3^7=2187": True, "units_digit=1": True}


@pytest.mark.parametrize(
    "text",
    [
        "3^7=2187，个位数字是 7。",
        "3^7=2187，个位数字循环为 3,9,7,1，所以是 7。",
        "3^7=2187，个位依次为 3、9、7、1 循环，答案是 7。",
        "3^7=2187，末位数字循环为一个周期。",
        "3^7=2187，个位数字是 10。",
    ],
)
def test_math_rejects_a_wrong_or_cycle_listed_units_digit(text):
    assert answer_rubric.math(text) == {"3^7=2187": True, "units_digit=1": False}


@pytest.mark.parametrize(
    ("text", "ok"),
    [
        ("3^7=2187。3^4 个位 1，周期为 4，因此 3^100 的个位数字是 7", False),
        ("3^7=2187，所以个位数字就是 **1**", True),
        ("3^7=2187，个位数字为 $\\boxed{1}$", True),
    ],
)
def test_math_reads_the_last_claim_without_markup(text, ok):
    assert answer_rubric.math(text)["units_digit=1"] is ok


def test_code_keeps_the_results_before_a_hang_and_reads_marked_lines_only():
    looping = """```python3
def chunk(lst, n):
    out, i = [], 0
    while i < len(lst):
        out.append(lst[i:i + n])
        i += n
    return out
```"""
    # n <= 0 never ends this loop: those two calls hit the limit, the four before them stand.
    assert answer_rubric.code(looping) == dict(
        split=True, even=True, short=True, empty=True, zero=False, negative=False
    )
    demo = """``` python
def chunk(lst, n):
    if n <= 0:
        raise ValueError("n must be positive")
    return [lst[i:i + n] for i in range(0, len(lst), n)]
print(chunk([1, 2, 3], 2), end="")
print(chunk([1, 2], 0))
```"""
    assert answer_rubric.code(demo) == dict.fromkeys(
        ["split", "even", "short", "empty", "zero", "negative"], True
    )


def test_code_runs_in_a_scratch_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    writes = """```python
open("left-behind.txt", "w").write("x")
def chunk(lst, n):
    return [] if n <= 0 else [lst[i:i + n] for i in range(0, len(lst), n)]
```"""
    assert all(answer_rubric.code(writes).values())
    assert sorted(p.name for p in tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    ("text", "ok"),
    [
        # The Qwen4 Q8 answer of 2026-12-19 22:55 UTC, cut: a check of 3^7 follows the result.
        (
            "**3¹⁰⁰ 的个位数字是 1**\n\n（顺便验证规律：7 ÷ 4 余 3，对应循环中第 3 个数字 7，"
            "而 2187 的个位确实是 7 ✓）",
            True,
        ),
        ("3^100 的个位数字是 1，而 2187 的个位是 7。", True),
        ("3^4 的个位是 1，所以 3^100 的个位数字是 7。", False),
        ("3^1000 的个位是 1，2187 的个位是 7。", False),
        ("3^2100 的个位是 1，2187 的个位是 7。", False),
        ("3¹⁰⁰⁰ 的个位是 1，2187 的个位是 7。", False),
        ("3 的第 100 次幂的个位是 1，2187 的个位是 7。", True),
        # The base of a power and the head of a cycle list are not claims.
        ("3^100 的个位与 3^4 的个位相同，都是 1。", True),
        ("3¹⁰⁰ 的个位数字就等于 3⁴ 的个位数字，即 1。", True),
        ("所以 3^100 的个位 = 3^4 的个位 = 1", True),
        (
            "\n100 ÷ 4 = 25，余 0，个位循环为 3、9、7、1，所以落在第 4 个。\n因此个位数字是 1。",
            True,
        ),
        # A claim about no named power outranks a later check of 2187.
        ("\n## 3¹⁰⁰ 的个位数字\n\n余数为 0，所以个位是 1。\n\n顺便验证：2187 的个位是 7。", True),
        # A power named on an earlier line is not the subject of a later line's claim.
        ("求 3^100 的个位。\n验证：7 ÷ 4 余 3，个位是 7。\n所以个位是 1。", True),
    ],
)
def test_math_reads_the_claim_about_3_to_the_100(text, ok):
    assert answer_rubric.math("3^7=2187。" + text) == {"3^7=2187": True, "units_digit=1": ok}


def test_code_reads_a_function_fenced_inside_a_markdown_quote():
    # The Ollama q4_K_M answer of 2026-12-19 22:55 UTC ends with this quoted one-liner.
    quoted = """```python
def chunk(lst, n):
    if n <= 0:
        raise ValueError(n)
    return [lst[i : i + n] for i in range(0, len(lst), n)]
```

> **一行版本**（如果不需要异常处理）：
> ```python
> def chunk(lst, n):
>     return [lst[i:i+n] for i in range(0, len(lst), n)] if lst and n > 0 else []
> ```"""
    source = (
        "def chunk(lst, n):\n"
        "    return [lst[i:i+n] for i in range(0, len(lst), n)] if lst and n > 0 else []\n"
    )
    assert answer_rubric.extract_code(quoted) == source
    assert answer_rubric.code(quoted) == dict.fromkeys(
        ["split", "even", "short", "empty", "zero", "negative"], True
    )


@pytest.mark.parametrize(
    "answer",
    [
        # A list item's quote, indented three spaces.
        "1. 一行版本：\n   > ```python\n   > def chunk(lst, n):\n"
        "   >     return [lst[i:i+n] for i in range(0, len(lst), n)] if lst and n > 0 else []\n"
        "   > ```",
        # A `>` operator at the start of an indented line is code, not a quote marker.
        "```python\ndef chunk(lst, n):\n    if not (\n        n\n        > 0\n    ):\n"
        "        raise ValueError(n)\n"
        "    return [lst[i:i + n] for i in range(0, len(lst), n)]\n```",
    ],
)
def test_code_reads_a_quoted_list_item_and_keeps_an_indented_operator(answer):
    assert answer_rubric.code(answer) == dict.fromkeys(
        ["split", "even", "short", "empty", "zero", "negative"], True
    )


def test_extract_code_keeps_a_doctest_prompt():
    doctest = '```python\ndef chunk(lst, n):\n    """\n    >>> chunk([1], 1)\n    """\n```'
    assert answer_rubric.extract_code(doctest) == (
        'def chunk(lst, n):\n    """\n    >>> chunk([1], 1)\n    """\n'
    )


def test_code_runs_the_fenced_function_in_a_child_and_passes_all_six_checks():
    correct = """说明：
```python
def chunk(lst, n):
    if n <= 0 or not lst:
        return []
    return [lst[i:i + n] for i in range(0, len(lst), n)]
```
"""
    assert answer_rubric.code(correct) == dict.fromkeys(
        ["split", "even", "short", "empty", "zero", "negative"], True
    )


def test_code_passes_a_guard_that_raises_its_own_value_error():
    raising = """```python
def chunk(lst, n):
    if n <= 0:
        raise ValueError(f"n 必须为正整数，当前值: {n}")
    if not lst:
        return []
    return [lst[i:i + n] for i in range(0, len(lst), n)]
```"""
    assert answer_rubric.code(raising) == dict.fromkeys(
        ["split", "even", "short", "empty", "zero", "negative"], True
    )


def test_code_fails_the_zero_check_for_a_function_without_a_guard():
    # range()'s own ValueError for a zero step is no guard; a negative step gives an empty range.
    missing_guard = """```python
def chunk(lst, n):
    return [lst[i:i + n] for i in range(0, len(lst), n)]
```"""
    result = answer_rubric.code(missing_guard)
    assert result == dict(split=True, even=True, short=True, empty=True, zero=False, negative=True)


def test_code_scores_zero_for_a_syntax_error_a_missing_function_and_a_hang(monkeypatch):
    none_pass = dict.fromkeys(["split", "even", "short", "empty", "zero", "negative"], False)
    assert answer_rubric.code("```python\ndef chunk(:\n```") == none_pass
    assert answer_rubric.code("没有代码") == none_pass
    monkeypatch.setattr(answer_rubric, "CODE_TIMEOUT", 0.3)
    hang = "```python\ndef chunk(lst, n):\n    while True:\n        pass\n```"
    assert answer_rubric.code(hang) == none_pass


def test_extract_code_prefers_the_last_block_with_the_function():
    text = "```python\ndef chunk(a, b):\n    return []\n```\n```python\nprint(1)\n```"
    assert "def chunk" in answer_rubric.extract_code(text)
    assert answer_rubric.extract_code("def chunk(a, b): return []") == "def chunk(a, b): return []"
    assert answer_rubric.extract_code("```python\nx = 1\n```") == "x = 1\n"
    assert answer_rubric.extract_code("nothing here") is None


def test_vision_checks_the_title_the_bar_count_and_each_label_with_its_value():
    good = (
        "标题是「本地模型评测 · 视觉测试」，共有 4 根柱子："
        "文本 0.82，图像 0.64，音频 0.41，视频 0.27。"
    )
    assert all(answer_rubric.vision(good).values())
    bad = "标题是测试，有3根柱子：文本 0.1，图像 0.2，音频 0.3，视频 0.4。"
    result = answer_rubric.vision(bad)
    assert result["title"] is False and result["bars_4"] is False
    assert result["文本=0.82"] is False and result["视频=0.27"] is False


def test_vision_refuses_swapped_values_in_a_table():
    swapped = (
        "标题：**本地模型评测 · 视觉测试**\n\n| 标签 | 数值 |\n|---|---|\n"
        "| 文本 | 0.64 |\n| 图像 | 0.82 |\n| 音频 | 0.27 |\n| 视频 | 0.41 |\n共 4 根柱子。"
    )
    assert answer_rubric.vision(swapped) == {
        "title": True,
        "bars_4": True,
        "文本=0.82": False,
        "图像=0.64": False,
        "音频=0.41": False,
        "视频=0.27": False,
    }


@pytest.mark.parametrize(
    ("text", "ok"),
    [
        ("有 14 根柱子", False),
        ("共 5 根柱子，第 4 根是音频", False),
        ("柱子数量：4", True),
        ("柱子的数量是 4", True),
        ("图中有**四**根柱子", True),
    ],
)
def test_vision_counts_bars_only_from_a_count(text, ok):
    assert answer_rubric.vision(text)["bars_4"] is ok


def test_tally_counts_the_passed_checks():
    assert answer_rubric.tally({"a": True, "b": False}) == {
        "passed": 1,
        "total": 2,
        "checks": {"a": True, "b": False},
    }
