"""Scores the evaluations share. Each refuses an input that would make its value meaningless."""

import math
import statistics
from collections.abc import Sequence


class Degenerate(ValueError):
    """A metric was asked for on an input that has no meaningful value: empty, zero or NaN."""


def edits(reference: str, hypothesis: str) -> tuple[int, int, int, int]:
    """Substitutions, deletions, insertions and the reference length, by Levenshtein alignment."""
    rows = len(reference) + 1
    cols = len(hypothesis) + 1
    cost = [[(0, 0, 0)] * cols for _ in range(rows)]
    for i in range(1, rows):
        cost[i][0] = (0, i, 0)
    for j in range(1, cols):
        cost[0][j] = (0, 0, j)
    for i in range(1, rows):
        for j in range(1, cols):
            if reference[i - 1] == hypothesis[j - 1]:
                cost[i][j] = cost[i - 1][j - 1]
                continue
            s, d, n = cost[i - 1][j - 1]
            options = [
                (s + 1, d, n),
                (cost[i - 1][j][0], cost[i - 1][j][1] + 1, cost[i - 1][j][2]),
                (cost[i][j - 1][0], cost[i][j - 1][1], cost[i][j - 1][2] + 1),
            ]
            cost[i][j] = min(options, key=sum)
    s, d, n = cost[-1][-1]
    return s, d, n, len(reference)


def error_rate(pairs: Sequence[tuple[str, str]]) -> float:
    """Error rate over (reference, hypothesis) pairs: total edits over total reference length."""
    total = errors = 0
    for reference, hypothesis in pairs:
        s, d, n, length = edits(reference, hypothesis)
        errors += s + d + n
        total += length
    return ratio(errors, total)


def ratio(numerator: float, denominator: float) -> float:
    """numerator / denominator, refusing a zero denominator or a NaN."""
    if denominator == 0:
        raise Degenerate("zero denominator")
    value = numerator / denominator
    if math.isnan(value):
        raise Degenerate("NaN")
    return value


def recall_at(ranks: Sequence[int], k: int) -> float:
    """The share of queries whose correct item ranks within the first k (ranks are 1-based)."""
    return ratio(sum(1 for rank in ranks if rank <= k), len(ranks))


def mean_reciprocal_rank(ranks: Sequence[int]) -> float:
    """Mean of 1/rank over queries (ranks are 1-based)."""
    return ratio(sum(1 / rank for rank in ranks), len(ranks))


def percentile(values: Sequence[float], share: float) -> float:
    """The value below which `share` (0 to 1) of the values lie, by linear interpolation."""
    if not values:
        raise Degenerate("no values")
    if len(values) == 1:
        return float(values[0])
    cuts = statistics.quantiles(values, n=100, method="inclusive")
    index = round(share * 100)
    if index <= 0:
        return float(min(values))
    if index >= 100:
        return float(max(values))
    return cuts[index - 1]
