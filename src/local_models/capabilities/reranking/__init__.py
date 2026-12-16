"""Reranking: put the right passage first among a query's candidates."""

from local_models.core.evaluations import Script

EVALUATIONS = {
    # hindsight-embed's Python is the one on this host with both mlx and mlx_lm.
    "recall": Script("rerank_eval.py", "hindsight-embed", heavy=True),
}
