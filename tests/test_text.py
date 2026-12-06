from srdgm.text import normalize, tokenize


def test_normalize_unifies_quotes_and_dashes():
    assert normalize("Hunter\u2019s Mark \u2014 Spell") == "hunter's mark - spell"


def test_normalize_drops_markdown_symbols():
    assert normalize("## **Fireball**") == "fireball"


def test_tokenize_removes_stopwords():
    assert tokenize("What is the range of fireball") == ["range", "fireball"]


def test_tokenize_light_plural_stemming():
    assert tokenize("spells") == ["spell"]
    assert tokenize("cantrips") == ["cantrip"]
    assert tokenize("spies") == ["spy"]
