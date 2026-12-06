"""Tests de srdgm.text : normalisation et tokenisation (aucun appel API)."""
from srdgm.text import normalize, tokenize


def test_normalize_lowercases_and_strips_markdown():
    assert normalize("## **Fireball**  `spell`") == "fireball spell"


def test_normalize_unifies_quotes_and_dashes():
    assert normalize("It\u2019s a \u2013 test") == "it's a - test"


def test_tokenize_removes_stopwords():
    assert tokenize("What is the range of a spell") == ["range", "spell"]


def test_tokenize_light_plural_stemming():
    assert tokenize("goblins") == ["goblin"]
    assert tokenize("abilities") == ["ability"]
    assert tokenize("class") == ["class"]  # "ss" is kept
