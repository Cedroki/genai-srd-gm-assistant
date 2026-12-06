import json
import shutil
from pathlib import Path

import pytest

from srdgm.tools import CharacterStore

SRC = Path(__file__).resolve().parent.parent / "data" / "characters"


@pytest.fixture
def store(tmp_path):
    shutil.copytree(SRC, tmp_path / "chars")
    return CharacterStore(tmp_path / "chars")


def test_names_are_listed(store):
    assert store.names() == ["elara", "garrick"]


def test_get_is_case_insensitive(store):
    assert store.get("Garrick")["name"] == "Garrick"


def test_unknown_character(store):
    out = store.get("nobody")
    assert "error" in out and "garrick" in out["available"]


def test_update_needs_confirmation(store):
    out = store.update("garrick", "gold", "50", confirm=lambda a: False)
    assert out["status"] == "cancelled"
    assert store.get("garrick")["gold"] == 120


def test_update_saved_when_confirmed(store):
    out = store.update("garrick", "gold", "50", confirm=lambda a: True)
    assert out["status"] == "saved"
    assert store.get("garrick")["gold"] == 50


def test_hp_is_clamped_to_max(store):
    store.update("garrick", "hp_current", "999", confirm=lambda a: True)
    assert store.get("garrick")["hp_current"] == store.get("garrick")["hp_max"]


def test_conditions_parsed_from_comma_list(store):
    store.update("garrick", "conditions", "poisoned, prone", confirm=lambda a: True)
    assert store.get("garrick")["conditions"] == ["poisoned", "prone"]


def test_non_editable_field_is_refused(store):
    assert "error" in store.update("garrick", "level", "20", confirm=lambda a: True)
