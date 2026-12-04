"""Hybrid retrieval: BM25 + dense embeddings, fused with Reciprocal Rank Fusion (from scratch)."""
import json
from functools import lru_cache

import numpy as np

from .bm25 import BM25
from .config import EMBED_MODEL, INDEX_DIR
from .llm import embed


def rrf(rankings: list[list[int]], k: int = 60) -> list[int]:
    """Reciprocal Rank Fusion: score(d) = sum_r 1 / (k + rank_r(d))."""
    score: dict[int, float] = {}
    for ranking in rankings:
        for rank, d in enumerate(ranking, start=1):
            score[d] = score.get(d, 0.0) + 1.0 / (k + rank)
    return sorted(score, key=score.get, reverse=True)


class Retriever:
    def __init__(self):
        path = INDEX_DIR / "chunks.jsonl"
        if not path.exists():
            raise RuntimeError("Index missing: run `python -m srdgm.ingest` first")
        self.chunks = [json.loads(l) for l in path.open(encoding="utf-8")]
        self.vecs = np.load(INDEX_DIR / "embeddings.npy")
        self.bm25 = BM25([c["text"] for c in self.chunks])
        self._qcache: dict[str, np.ndarray] = {}

    def _qvec(self, query, usage=None):
        if query not in self._qcache:
            v = np.array(embed([query], EMBED_MODEL, usage)[0], dtype=np.float32)
            self._qcache[query] = v / np.linalg.norm(v)
        return self._qcache[query]

    def dense(self, query, k=10, usage=None):
        sims = self.vecs @ self._qvec(query, usage)
        return list(np.argsort(-sims)[:k])

    def search(self, query, k=5, mode="hybrid", usage=None, pool=50):
        if mode == "bm25":
            return self.bm25.search(query, k)
        if mode == "dense":
            return [int(i) for i in self.dense(query, k, usage)]
        fused = rrf([self.bm25.search(query, pool), [int(i) for i in self.dense(query, pool, usage)]])
        return fused[:k]


@lru_cache(maxsize=1)
def get_retriever() -> Retriever:
    return Retriever()
