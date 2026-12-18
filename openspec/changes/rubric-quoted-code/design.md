## Context

`answer_rubric.py` scores the four smoke answers from their saved text. Its math check reads the
last units-digit claim (`个位` or `末位` and a number), and its code check executes the last
fenced block that defines `chunk`. The run of 2026-12-19 at 22:55 UTC had two answers that the
rules misread. One is a math answer whose conclusion is "3¹⁰⁰ 的个位数字是 1", followed by a
check of the cycle at 3^7 that ends "2187 的个位确实是 7". The other is a code answer whose last
block is a one-liner fenced inside a Markdown quote, so every line of the block began with `> `.

## Goals / Non-Goals

**Goals:** the claim about 3^100 decides the math check; a function fenced inside a quote is
executed as code; the three answers of the run that were correct score as correct when the run
is repeated.

**Non-Goals:** rescoring the saved rows into the evidence (the run is repeated under the fixed
rubric); other rubric changes.

## Decisions

- **The claim that names the exponent.** A claim names the exponent when `100` (not as part of
  a longer number) or `¹⁰⁰` appears in the text before it, from the start of its line or the
  end of the previous claim, whichever is later. The last claim that names it decides; when no
  claim names it, the last claim decides, as before. Reading only the claim's own line keeps a `100`
  in an earlier sentence from naming a later claim about another power.
- **Quote markers removed first.** `QUOTE` removes one or more `>` markers, each followed by a
  space, a tab or the line end, at the start of every line before fences are found. A `>>>`
  doctest prompt inside a docstring is not a quote marker and is kept, so a function whose
  docstring has an example still parses.

The two rules were checked against the sixteen saved answers of the two runs of 2026-12-19:
every answer but the Ollama math answer, which has no text, passes all its checks.

## Risks / Trade-offs

- An answer that names 100 before a wrong claim and gives the right digit only in a later line
  that does not name it now fails; the old rule passed it. The prompt asks for 3^100's units
  digit, so a conclusion that does not name the power is the weaker reading.
- A Python line that starts with `> ` inside a fence is not valid Python, so removing the marker
  cannot change a block that ran before.
