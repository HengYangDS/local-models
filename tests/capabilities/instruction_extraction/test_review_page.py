"""The review page: every card value reaches innerHTML escaped, and the guards stay in place."""

import re

from local_models.capabilities.instruction_extraction import render_cards


def function(name):
    page = render_cards.PAGE
    start = page.index(f"function {name}(")
    end = page.find("\nfunction ", start + 1)
    return page[start : len(page) if end == -1 else end]


def template_expressions(js):
    """Every `${...}` expression inside the template literals of a render function."""
    found, i = [], 0
    while (i := js.find("${", i)) != -1:
        depth, j = 1, i + 2
        while depth:
            if js[j] == "{":
                depth += 1
            elif js[j] == "}":
                depth -= 1
            j += 1
        found.append(js[i + 2 : j - 1])
        i = j
    return found


def without_escapes(expr):
    """The expression with every esc(...) call removed."""
    out, i = [], 0
    while i < len(expr):
        if expr.startswith("esc(", i):
            depth, i = 1, i + 4
            while depth:
                depth += {"(": 1, ")": -1}.get(expr[i], 0)
                i += 1
        else:
            out.append(expr[i])
            i += 1
    return "".join(out)


def test_every_card_value_in_the_html_templates_is_escaped():
    page = render_cards.PAGE
    assert "function esc(s)" in page and "&lt;" in page and "&gt;" in page
    sensitive = re.compile(
        r"c\.(text|kind|confidence|reading|evidence|target)\b|\bm\.|label\(|\breading\b"
        r"|\blevel\b|\bkind\b|others\.join"
    )
    expressions = template_expressions(function("render")) + template_expressions(
        function("summary")
    )
    assert any("c.confidence" in e for e in expressions)
    for expr in expressions:
        assert not sensitive.search(without_escapes(expr)), expr


def test_the_page_guards_its_inputs_and_timing():
    page = render_cards.PAGE
    assert (
        "e.repeat" in page
        and 't.tagName === "TEXTAREA"' in page
        and 't.tagName === "INPUT"' in page
    )
    assert "URL.revokeObjectURL" in page
    assert "secs[n / 2 - 1] + secs[n / 2]" in page
    assert "function restore(raw)" in page and "KEYS.has(k)" in page
    assert "catch (e) { saveFailed = true; }" in page
