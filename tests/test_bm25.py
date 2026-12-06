"""Tests de l'implementation BM25 maison (aucun appel API)."""
from srdgm.bm25 import BM25

DOCS = [
    "Fireball is a third level evocation spell dealing fire damage",
    "The goblin is a small humanoid creature",
    "Healing word restores hit points to a creature",
]


def test_search_ranks_matching_document_first():
    bm = BM25(DOCS)
    assert bm.search("fireball spell", k=3)[0] == 0
    assert bm.search("goblin", k=3)[0] == 1


def test_unknown_terms_give_no_scores():
    assert BM25(DOCS).scores("dragon") == {}


def test_search_respects_k():
    assert len(BM25(DOCS).search("creature", k=1)) == 1


def test_idf_is_always_positive():
    assert all(v > 0 for v in BM25(DOCS).idf.values())
