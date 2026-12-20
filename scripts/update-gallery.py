#!/usr/bin/env python3
"""Rebuild the "More from the job site" photo list in index.html.

Reads every picture in the images/ folder and rewrites the block between
<!-- PHOTOS:START --> and <!-- PHOTOS:END --> in index.html.
Newest file name first (WhatsApp and phone photos carry the date in their name).

Run by hand:   python3 scripts/update-gallery.py
It also runs automatically on GitHub whenever the images/ folder changes.
Uses only the Python standard library.
"""
import html
import pathlib
import re
import sys
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMAGES = ROOT / "images"
PAGE = ROOT / "index.html"
THUMBS = ROOT / "thumbs"
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
START, END = "<!-- PHOTOS:START -->", "<!-- PHOTOS:END -->"
DESCRIPTIONS = IMAGES / "descriptions.txt"
DEFAULT_ALT = "Recent plumbing job by H Pro Plumbing"


def load_descriptions() -> dict:
    """Read 'file name | description' lines from images/descriptions.txt (optional)."""
    found = {}
    if DESCRIPTIONS.exists():
        for line in DESCRIPTIONS.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "|" in line:
                name, text = line.split("|", 1)
                found[name.strip()] = text.strip()
    return found


def alt_text(name: str, described: dict) -> str:
    """Best description for a photo: its line in descriptions.txt, else its file name
    if that reads like words (e.g. kitchen-sink-install.jpg), else a generic default."""
    if described.get(name):
        return described[name]
    stem = pathlib.Path(name).stem
    if stem and not re.search(r"\d", stem):
        words = re.sub(r"[-_]+", " ", stem).strip()
        if words:
            return words[0].upper() + words[1:]
    return DEFAULT_ALT


def main() -> int:
    described = load_descriptions()
    names = sorted(
        (p.name for p in IMAGES.iterdir()
         if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in EXTENSIONS),
        reverse=True,
    )

    tiles = []
    for name in names:
        url = "images/" + urllib.parse.quote(name)
        # The grid shows the small square preview from thumbs/ (made by clean-images.py);
        # tapping opens the full photo. Without a preview, the full photo is used.
        thumb = THUMBS / (name + ".webp")
        src = "thumbs/" + urllib.parse.quote(thumb.name) if thumb.exists() else url
        tiles.append(
            f'          <a href="{url}" target="_blank" rel="noopener">'
            f'<img src="{src}" width="480" height="480" loading="lazy" decoding="async" '
            f'alt="{html.escape(alt_text(name, described), quote=True)}"></a>'
        )
    block = START + "\n" + "\n".join(tiles) + ("\n" if tiles else "") + END

    page = PAGE.read_text(encoding="utf-8")
    found = re.search(re.escape(START) + r".*?" + re.escape(END), page, re.DOTALL)
    if not found:
        print("Could not find the PHOTOS:START / PHOTOS:END markers in index.html", file=sys.stderr)
        return 1

    updated = page[:found.start()] + block + page[found.end():]
    if updated != page:
        PAGE.write_text(updated, encoding="utf-8")
        print(f"Updated index.html with {len(names)} photos.")
    else:
        print(f"Already up to date ({len(names)} photos).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
