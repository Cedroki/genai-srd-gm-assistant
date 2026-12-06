"""Render docs/fiche_theme.md to docs/fiche_theme.pdf (one A4 page) with a headless browser."""
import subprocess
import sys
from pathlib import Path

import markdown

DOCS = Path(__file__).resolve().parent
CSS = """@page{size:A4;margin:13mm 15mm}
body{font-family:'Segoe UI',Arial,sans-serif;font-size:9.6pt;line-height:1.32;color:#1f2933}
h1{font-size:15pt;color:#7a1f4c;border-left:5px solid #b0306a;padding-left:8px;margin:0 0 4px}
h2{font-size:11pt;color:#0f5c86;margin:9px 0 3px;border-bottom:1px solid #d5dde3}
p{margin:3px 0} ul,ol{margin:2px 0;padding-left:18px} li{margin:1px 0}
table{border-collapse:collapse;width:100%;margin:3px 0} td,th{border:1px solid #d5dde3;padding:2px 6px;vertical-align:top}
td:first-child{font-weight:600;background:#f2f5f7;width:22%} code{font-size:8.6pt}"""


def main(name="fiche_theme"):
    src = DOCS / f"{name}.md"
    html = DOCS / f"{name}.html"
    pdf = DOCS / f"{name}.pdf"
    body = markdown.markdown(src.read_text(encoding="utf-8"), extensions=["tables"])
    html.write_text(f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><style>{CSS}</style></head>"
                    f"<body>{body}</body></html>", encoding="utf-8")
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    subprocess.run([edge, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True)
    html.unlink()
    print(pdf)


if __name__ == "__main__":
    main(*sys.argv[1:])
