"""Render docs/fiche_theme.md to docs/fiche_theme.pdf (one A4 page) with headless Chrome.

Usage: python docs/build_pdf.py [name]   (default: fiche_theme)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

DOCS = Path(__file__).resolve().parent
BROWSER = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
CSS = """@page{size:A4;margin:20mm 22mm}
body{font-family:Calibri,Carlito,Arial,sans-serif;font-size:11pt;line-height:1.3;color:#000;text-align:justify}
h1{font-size:15pt;text-align:center;margin:0 0 2px}
h1 + p{text-align:center;margin-bottom:12px}
h2{font-size:12pt;margin:12px 0 3px}
p{margin:0 0 5px} ol{margin:2px 0 5px;padding-left:20px} li{margin:0 0 3px}"""


def main(name="fiche_theme"):
    src = DOCS / f"{name}.md"
    html = DOCS / f"{name}.html"
    pdf = DOCS / f"{name}.pdf"
    body = markdown.markdown(src.read_text(encoding="utf-8"), extensions=["tables"])
    html.write_text(f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><style>{CSS}</style></head>"
                    f"<body>{body}</body></html>", encoding="utf-8")
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([BROWSER, "--headless", "--disable-gpu", f"--user-data-dir={profile}",
                        "--no-pdf-header-footer", f"--print-to-pdf={pdf}", html.as_uri()],
                       check=True, capture_output=True, timeout=120)
    html.unlink()
    if not pdf.exists():
        sys.exit("PDF was not written")
    print(pdf)


if __name__ == "__main__":
    main(*sys.argv[1:])
