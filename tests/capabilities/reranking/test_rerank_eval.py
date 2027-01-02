"""rerank_eval: the reranker choice, the score order, the pair scores and the snapshot refusal."""

import contextlib
import sys
import types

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


def test_cross_scores_returns_one_logit_per_doc_in_batches(monkeypatch):
    monkeypatch.setitem(sys.modules, "torch", types.SimpleNamespace(no_grad=contextlib.nullcontext))
    docs = [f"d{i}" for i in range(20)]
    values = {doc: float(int(doc[1:]) % 7) for doc in docs}

    class Logits:
        def __init__(self, rows):
            self.rows = rows

        def squeeze(self, dim):
            assert dim == -1
            return self

        def tolist(self):
            return self.rows

    class Tokenizer:
        def __init__(self):
            self.sizes = []
            self.options = None

        def __call__(self, queries, chunk, **options):
            assert queries == ["q"] * len(chunk)
            self.sizes.append(len(chunk))
            self.options = options
            return {"pairs": list(chunk)}

    class Network:
        def __call__(self, pairs):
            return types.SimpleNamespace(logits=Logits([values[p] for p in pairs]))

    tokenizer = Tokenizer()
    scores = rerank_eval.cross_scores(tokenizer, Network(), "q", docs)
    assert scores == [values[d] for d in docs]
    assert tokenizer.sizes == [16, 4]
    assert tokenizer.options["max_length"] == 512 and tokenizer.options["truncation"]
    assert rerank_eval.by_score(scores, docs)[0] == "d6"
