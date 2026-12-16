import math

import pytest

from local_models.core import metrics


def test_edits_count_each_kind():
    assert metrics.edits("abc", "abc") == (0, 0, 0, 3)
    assert metrics.edits("abc", "abd") == (1, 0, 0, 3)
    assert metrics.edits("abc", "ab") == (0, 1, 0, 3)
    assert metrics.edits("ab", "abc") == (0, 0, 1, 2)


def test_error_rate_pools_edits_over_reference_length():
    assert metrics.error_rate([("今天下雨", "今天下雪"), ("好", "好")]) == pytest.approx(1 / 5)


def test_error_rate_refuses_empty_references():
    with pytest.raises(metrics.Degenerate):
        metrics.error_rate([("", "x")])


def test_ratio_refuses_zero_and_nan():
    with pytest.raises(metrics.Degenerate):
        metrics.ratio(1, 0)
    with pytest.raises(metrics.Degenerate):
        metrics.ratio(math.nan, 1)


def test_ranking_metrics():
    assert metrics.recall_at([1, 2, 5], 1) == pytest.approx(1 / 3)
    assert metrics.recall_at([1, 2, 5], 5) == 1.0
    assert metrics.mean_reciprocal_rank([1, 2, 4]) == pytest.approx((1 + 0.5 + 0.25) / 3)
    with pytest.raises(metrics.Degenerate):
        metrics.recall_at([], 1)


def test_percentile_edges_and_middle():
    values = [1.0, 2.0, 3.0, 4.0, 5.0]
    assert metrics.percentile(values, 0.5) == 3.0
    assert metrics.percentile(values, 0) == 1.0
    assert metrics.percentile(values, 1) == 5.0
    assert metrics.percentile([7.0], 0.9) == 7.0
    with pytest.raises(metrics.Degenerate):
        metrics.percentile([], 0.5)
