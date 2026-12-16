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
    if any(ch in BIG for ch in run):
        # 万/亿 split the run into sections that are each parsed on their own.
        total, rest = 0, run
        for unit, scale in (("亿", 100_000_000), ("万", 10_000)):
            if unit in rest:
                head, rest = rest.split(unit, 1)
                total += _cn_section(head) * scale if head else 0
        return str(total + _cn_section(rest)) if total or rest else run
    return str(_cn_section(run))


def _cn_section(run: str) -> int:
    total, digit = 0, None
    for ch in run:
        if ch in DIGITS:
            digit = DIGITS[ch]
        elif ch in UNITS:
            total += (1 if digit is None else digit) * UNITS[ch]
            digit = None
        else:
            return 0
    return total + (0 if digit is None else digit)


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
        print(f"{c:8} -> {normalise_numbers(c)}")
    print()
    print(normalise_numbers("桥下垂直净空十五米。该项目于二零一一年八月完工"))
    print(normalise_numbers("桥下垂直净空 15 米。该项目于 2011 年 8 月完工"))
