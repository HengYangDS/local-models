import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
from local_models.core import screen

DIGITS = {
    "零": 0,
    "〇": 0,
    "一": 1,
    "二": 2,
    "两": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
}
UNITS = {"十": 10, "百": 100, "千": 1000}
BIG = {"万": 10_000, "亿": 100_000_000}
NUMERALS = "".join(DIGITS) + "".join(UNITS) + "".join(BIG)


def cn_run_to_number(text: str) -> str:
    """One run of Chinese numerals as an Arabic number, or the run unchanged."""
    run = text
    if not any(ch in UNITS or ch in BIG for ch in run):
        # No unit characters: read digit by digit, as years and phone numbers are said.
        if all(ch in DIGITS for ch in run):
            return "".join(str(DIGITS[ch]) for ch in run)
        return run
    number = _cn_number(run)
    return run if number is None else str(number)


def _cn_number(run: str) -> int | None:
    """A numeral run, or None when no well-formed number reads from it."""
    if not any(ch in BIG for ch in run):
        return _cn_small(run)
    total, scale, rest = 0, 1, run
    for unit, size in (("亿", 100_000_000), ("万", 10_000)):
        if unit in rest:
            head, rest = rest.split(unit, 1)
            if not head:
                # 万一, 万万, 万五千: a 万/亿 with nothing in front is not a numeral.
                return None
            value = _cn_number(head)
            if value is None:
                return None
            total += value * size
            scale = size
    if not rest:
        return total
    if total and len(rest) == 1 and rest in DIGITS and DIGITS[rest]:
        # Spoken shorthand: 三万五 is 三万 + 五千.
        return total + DIGITS[rest] * (scale // 10)
    low = _cn_small(rest)
    return None if low is None else total + low


def _cn_small(run: str) -> int | None:
    """One unit-bearing section below 万, or None when it is not well formed."""
    if not run:
        return None
    total, digit, last_unit, zero = 0, None, None, False
    for ch in run:
        if ch in DIGITS:
            if digit is not None:
                # Two digits in a row inside a unit run (三四, 一二…十) is not a number this
                # parser can trust; leave the run unchanged rather than invent one.
                return None
            if DIGITS[ch] == 0:
                zero = True
                continue
            digit = DIGITS[ch]
        elif ch in UNITS:
            total += (1 if digit is None else digit) * UNITS[ch]
            digit, last_unit, zero = None, UNITS[ch], False
        else:
            return None
    if digit is not None:
        if last_unit and last_unit > 10 and not zero:
            # Spoken shorthand: 一百五 is 150, 一千二 is 1200, 两百五 is 250.
            total += digit * (last_unit // 10)
        else:
            total += digit
    return total


def normalise_numbers(text: str) -> str:
    """Chinese numerals as Arabic digits, punctuation dropped, for a like-for-like count."""
    out, run = [], []
    for ch in text:
        if ch in NUMERALS:
            run.append(ch)
            continue
        if run:
            out.append(cn_run_to_number("".join(run)))
            run = []
        if ch.isalnum():
            out.append(ch.lower())
    if run:
        out.append(cn_run_to_number("".join(run)))
    return "".join(out)


if __name__ == "__main__":
    cases = [
        "十五",
        "二十",
        "一百五十",
        "两百",
        "二零一一",
        "二零零二",
        "七十多",
        "一千六百",
        "三万五千",
        "十",
        "零",
        "九十九",
        "一米",
        "R2",
    ]
    for c in cases:
        screen.info(f"{c:8} -> {normalise_numbers(c)}")
    screen.info("")
    screen.info(normalise_numbers("桥下垂直净空十五米。该项目于二零一一年八月完工"))
    screen.info(normalise_numbers("桥下垂直净空 15 米。该项目于 2011 年 8 月完工"))
