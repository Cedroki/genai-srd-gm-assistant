"""Build the index: markdown chunking by headings + OpenAI embeddings.

Usage: python -m srdgm.ingest
"""
import json
import re

import numpy as np

from .config import CORPUS_DIR, EMBED_MODEL, INDEX_DIR
from .llm import Usage, embed

MAX_CHARS = 1800
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")


def _split_long(body: str, max_chars=MAX_CHARS):
    """Split a section body into pieces <= max_chars, on paragraphs then lines."""
    units = []
    for para in re.split(r"\n\s*\n", body):
        if len(para) <= max_chars:
            units.append(para)
        else:  # long table or list: split by lines
            units.extend(para.splitlines())
    pieces, cur = [], ""
    header_row = ""
    for u in units:
        if u.lstrip().startswith("|") and not header_row:
            header_row = u
        if cur and len(cur) + len(u) + 2 > max_chars:
            pieces.append(cur)
            # repeat a table header in continuation pieces so rows keep their meaning
            cur = (header_row + "\n" if u.lstrip().startswith("|") and header_row else "") + u
        else:
            cur = f"{cur}\n\n{u}" if cur and not u.lstrip().startswith("|") else (f"{cur}\n{u}" if cur else u)
        if not u.lstrip().startswith("|"):
            header_row = ""
    if cur:
        pieces.append(cur)
    return pieces


def chunk_file(path):
    rel = path.relative_to(CORPUS_DIR).as_posix()
    lines = path.read_text(encoding="utf-8").splitlines()
    stack, body, chunks = [], [], []

    def flush():
        text = "\n".join(body).strip()
        if len(re.sub(r"[\s\-#*|:]", "", text)) < 40:
            return
        title = " > ".join(h for _, h in stack) or rel
        for piece in _split_long(text):
            chunks.append({"source": rel, "title": title, "text": f"{title}\n\n{piece.strip()}"})

    for line in lines:
        m = HEADING.match(line)
        if m:
            flush()
            body = []
            level = len(m.group(1))
            stack = [(l, h) for l, h in stack if l < level] + [(level, m.group(2).strip())]
        else:
            body.append(line)
    flush()
    return chunks


def build_chunks():
    chunks = []
    for p in sorted(CORPUS_DIR.rglob("*.md")):
        if p.name == "Legal.md":
            continue
        chunks.extend(chunk_file(p))
    for i, c in enumerate(chunks):
        c["id"] = i
    return chunks


def main():
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    chunks = build_chunks()
    with open(INDEX_DIR / "chunks.jsonl", "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    usage = Usage()
    vecs = np.array(embed([c["text"] for c in chunks], EMBED_MODEL, usage), dtype=np.float32)
    vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
    np.save(INDEX_DIR / "embeddings.npy", vecs)
    print(f"{len(chunks)} chunks, {usage.tokens_in} embedding tokens, cost ${usage.cost:.4f}")


if __name__ == "__main__":
    main()
