"""rerank_eval: the reranker choice, the score order and the snapshot refusal."""

import pytest

from local_models.capabilities.reranking.scripts import rerank_eval
from local_models.core import catalog


def test_the_default_reranker_is_jina_and_an_unknown_name_is_refused():
    assert rerank_eval.parser().parse_args([]).reranker == "jina"
    assert rerank_eval.parser().parse_args(["--reranker", "mmarco"]).reranker == "mmarco"
    with pytest.raises(SystemExit) as error:
        rerank_eval.parser().parse_args(["--reranker", "nope"])
    assert error.value.code == 2


def test_by_score_ranks_the_highest_first_and_keeps_a_tie_in_order():
    assert rerank_eval.by_score([0.1, 0.9, 0.5], ["a", "b", "c"]) == ["b", "c", "a"]
    assert rerank_eval.by_score([0.5, 0.5, 0.2], ["a", "b", "c"]) == ["a", "b", "c"]


def test_each_reranker_names_a_catalog_model():
    models = catalog.load().models
    for name in rerank_eval.RERANKERS:
        assert rerank_eval.RERANKERS[name] in models


def test_a_missing_snapshot_is_refused(monkeypatch, tmp_path):
    model = catalog.Model(
        "mmarco-minilm-l12",
        "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1",
        "hindsight-embed",
        "hf",
        revision="abc",
    )
    monkeypatch.setattr(
        catalog, "load", lambda: catalog.Catalog({}, {"mmarco-minilm-l12": model}, {}, {}, {})
    )
    monkeypatch.setenv("HF_HUB_CACHE", str(tmp_path))
    with pytest.raises(SystemExit, match="snapshot not found"):
        rerank_eval.load_reranker("mmarco")
