from pathlib import Path

from srdgm import ingest
from srdgm.ingest import MAX_CHARS, _split_long, chunk_file


def _write(tmp_path, monkeypatch, content, name="Test.md"):
    monkeypatch.setattr(ingest, "CORPUS_DIR", tmp_path)
    p = Path(tmp_path) / name
    p.write_text(content, encoding="utf-8")
    return p


SECTION = "This paragraph is long enough to be kept as a chunk of the index. " * 2


def test_chunks_follow_heading_hierarchy(tmp_path, monkeypatch):
    p = _write(tmp_path, monkeypatch, f"# Spells\n\n## Fireball\n\n{SECTION}\n\n## Shield\n\n{SECTION}\n")
    titles = [c["title"] for c in chunk_file(p)]
    assert titles == ["Spells > Fireball", "Spells > Shield"]


def test_chunk_text_starts_with_its_title(tmp_path, monkeypatch):
    p = _write(tmp_path, monkeypatch, f"# Rules\n\n{SECTION}\n")
    assert chunk_file(p)[0]["text"].startswith("Rules\n\n")


def test_tiny_sections_are_dropped(tmp_path, monkeypatch):
    p = _write(tmp_path, monkeypatch, f"# A\n\nshort\n\n# B\n\n{SECTION}\n")
    assert [c["title"] for c in chunk_file(p)] == ["B"]


def test_source_is_relative_path(tmp_path, monkeypatch):
    p = _write(tmp_path, monkeypatch, f"# A\n\n{SECTION}\n")
    assert chunk_file(p)[0]["source"] == "Test.md"


def test_long_body_is_split_under_limit():
    body = "\n\n".join(["word " * 100] * 20)
    pieces = _split_long(body)
    assert len(pieces) > 1
    assert all(len(x) <= MAX_CHARS for x in pieces)


def test_long_table_repeats_its_header_row():
    header = "| Name | Cost |\n|---|---|"
    rows = "\n".join(f"| Item number {i} | {i} gp |" for i in range(200))
    pieces = _split_long(f"{header}\n{rows}")
    assert len(pieces) > 1
    assert all("| Name | Cost |" in p for p in pieces)
