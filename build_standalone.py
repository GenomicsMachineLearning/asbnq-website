"""Build a single-file copy of the site for emailing.

index.html loads photos from the images/ folder, so sending index.html on
its own shows no pictures. This script embeds every images/... file into
the HTML as a data URI and writes share/ASBNQ-website.html.

Usage:  python3 build_standalone.py
"""
import base64
import mimetypes
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "index.html"
OUT = ROOT / "share" / "ASBNQ-website.html"


def to_data_uri(match: re.Match) -> str:
    rel = match.group(0)
    path = ROOT / rel
    if not path.is_file():
        raise SystemExit(f"Missing image referenced in index.html: {rel}")
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


html = SRC.read_text(encoding="utf-8")
html, n = re.subn(r"images/[\w\-/]+\.(?:jpe?g|png|webp|gif|svg)", to_data_uri, html)
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print(f"Embedded {n} images -> {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.0f} KB)")
