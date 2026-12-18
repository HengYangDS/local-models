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

- **Each claim has a subject.** The subject of a units-digit claim is the exponent of the last
  power of 3 written before it (`3^100`, `3¹⁰⁰`, `3 的 100 次方`, `3 的第 100 次幂`), with `2187`
  read as 3^7, in the text from the start of its line or the end of the previous claim,
  whichever is later. The last claim about 3^100 decides; when there is none, the last claim
  about no named power; when every claim names another power, the last claim, as before.
  Reading only the claim's own line keeps a power named on an earlier line from becoming the
  subject of a later line's check.
- **The base of a power is no claim.** A number followed by `^`, a superscript digit or
  another digit, or the first item of a list such as `3、9、7、1`, is not read as a claim, so
  `3^100 的个位与 3^4 的个位相同，都是 1` reads one claim, 1, not 3 and then 1.
- **Quote markers removed first.** `QUOTE` removes one or more `>` markers, each indented at
  most three spaces as CommonMark allows and followed by a space, a tab or the line end, at the
  start of every line before fences are found. A `>>>` doctest prompt is not a quote marker,
  and a `>` indented four or more spaces is code, such as an operator that starts a continued
  line.

The rules were checked against the sixteen saved answers of the two runs of 2026-12-19: every
answer but the Ollama math answer, which has no text, passes all its checks.

### Review findings

An independent review of 81c06d4 on 2026-12-19 reported five findings; each is answered:

1. The claim pattern read the base of `3^4` or the head of a cycle list as a claim, and on a
   line that names 100 that misread decided. Answered by the subject rule and the base
   exclusion above, with the reviewer's four inputs as test cases.
2. `QUOTE` stripped any indentation before `>`, so an operator at the start of an indented
   continuation line was removed and a valid function failed. Answered by the three-space
   limit, with that function as a test case.
3. Nothing tested the line bound. Answered with a case where a power on an earlier line would
   otherwise become the subject of a later check.
4. Nothing tested the digit bounds of the exponent. Answered with `3^2100` and `3¹⁰⁰⁰` cases,
   both of which the subject rule reads as other powers, and with a quoted list-item case for
   the indented marker.
5. Gaps the old rule also had: `3**100` becomes `3100` once emphasis is removed, `3 的一百次方`
   names no power, and a heading that names 3¹⁰⁰ above a conclusion that does not. The heading
   case now passes, because a claim about no named power outranks a check of 2187, and is a
   test case; the other two are risks below.

## Risks / Trade-offs

- `3**100` and `3 的一百次方` name no power, so a claim after them falls back to the claims
  about no named power; a later check that names 2187 still does not decide over it.
- An answer whose only claims all name powers other than 100 is read by its last claim, as
  before.
- A quote inside a list item indented four or more spaces is not stripped, so a function fenced
  there is not executed; CommonMark reads such a line as code too.
