"""Tests des outils de l'agent : des, calculatrice, fiches de personnages."""
import json
import random

from srdgm.tools import CharacterStore, calculator, dice


def test_dice_statistics():
    r = dice("2d6+3", random.Random(0))
    assert r["average"] == 10 and r["min"] == 5 and r["max"] == 15
    assert 5 <= r["example_roll"] <= 15


def test_dice_negative_modifier():
    r = dice("1d8-1", random.Random(0))
    assert r["min"] == 0 and r["max"] == 7


def test_dice_invalid_expression():
    assert "error" in dice("hello")
    assert "error" in dice("5000d6")


def test_calculator_basic_and_unsafe():
    assert calculator("8 + 3 * 4")["result"] == 20
    assert "error" in calculator("__import__('os')")


def _store(tmp_path):
    sheet = {"name": "Test", "hp_max": 20, "hp_current": 10, "gold": 5, "exhaustion": 0, "conditions": []}
    (tmp_path / "test.json").write_text(json.dumps(sheet), encoding="utf-8")
    return CharacterStore(tmp_path)


def test_character_read_and_missing(tmp_path):
    store = _store(tmp_path)
    assert store.get("Test")["gold"] == 5
    assert "error" in store.get("nobody")


def test_character_update_requires_confirmation(tmp_path):
    store = _store(tmp_path)
    assert store.update("test", "gold", 50, confirm=lambda a: False)["status"] == "cancelled"
    assert store.get("test")["gold"] == 5
    assert store.update("test", "gold", 50, confirm=lambda a: True)["status"] == "saved"
    assert store.get("test")["gold"] == 50


def test_character_hp_is_clamped_and_fields_restricted(tmp_path):
    store = _store(tmp_path)
    store.update("test", "hp_current", 999, confirm=lambda a: True)
    assert store.get("test")["hp_current"] == 20
    assert "error" in store.update("test", "hp_max", 1, confirm=lambda a: True)
