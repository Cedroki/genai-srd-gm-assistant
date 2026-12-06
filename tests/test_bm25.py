from srdgm.bm25 import BM25

DOCS = [
    "Fireball: a bright streak flashes and explodes in a fiery blast.",
    "Longsword: a martial melee weapon dealing slashing damage.",
    "Healing Word: a creature regains hit points.",
]


def test_exact_term_ranks_first():
    bm = BM25(DOCS)
    assert bm.search("fireball", k=3)[0] == 0
    assert bm.search("longsword damage", k=3)[0] == 1


def test_unknown_term_returns_nothing():
    assert BM25(DOCS).search("zzzzunknown") == []


def test_k_limits_results():
    assert len(BM25(DOCS).search("a creature weapon spell", k=1)) <= 1
