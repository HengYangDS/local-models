"""The review page: every card value reaches innerHTML escaped, and the guards stay in place."""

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


# What may reach innerHTML unescaped: counts, percentages, fixed labels, indices and HTML that a
# helper built from escaped parts. A new expression fails here until it is reviewed and listed.
UNESCAPED = {
    "",
    "CARDS.length",
    "Math.round(total)",
    "NOTE[l]",
    "acc.length",
    "c.record",
    "c.time",
    "done",
    "evidenceHtml",
    'known ? "" : ',
    'known ? "" : "selected"',
    'known ? "none" : "block"',
    "l",
    "lvl",
    "markHtml",
    "med.toFixed(1)",
    "n",
    "n - acc.length",
    "options",
    'others.length ?  : "无"',
    "pct(acc.length, n)",
    "pct(lvl, acc.length)",
    "pct(rd, acc.length)",
    "pick",
    "plain",
    "rd",
    "state.at + 1",
    'state.at === 0 ? "disabled" : ""',
    "targetHtml",
}


def test_every_card_value_in_the_html_templates_is_escaped():
    page = render_cards.PAGE
    assert "function esc(s)" in page and "&lt;" in page and "&gt;" in page
    expressions = template_expressions(function("render")) + template_expressions(
        function("summary")
    )
    assert any("c.confidence" in e for e in expressions)
    assert {without_escapes(expr) for expr in expressions} == UNESCAPED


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
