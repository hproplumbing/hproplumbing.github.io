#!/usr/bin/env python3
"""Clean every photo in images/ so it is safe and light to publish.

For each picture that needs it, this:
  * removes hidden metadata, above all the GPS location of the job site
    (also camera model, timestamps, and similar),
  * rotates it the right way up (phones often store sideways photos with a flag),
  * shrinks it so the longest side is at most 1600 pixels,
  * makes a small square preview in thumbs/ for the gallery grid
    (and removes previews of photos that were deleted).

Pictures that are already clean and small are NOT touched, so running this
again changes nothing.

Run by hand:   python3 scripts/clean-images.py      (needs:  pip install pillow)
It also runs automatically on GitHub whenever the images/ folder changes.
"""
import os
import pathlib
import sys

from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMAGES = ROOT / "images"
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_EDGE = 1600
QUALITY = 82
# Small square previews for the gallery grid (the full photo opens on tap).
THUMBS = ROOT / "thumbs"
THUMB_EDGE = 480
THUMB_QUALITY = 72


def needs_cleaning(img: Image.Image) -> bool:
    too_big = max(img.size) > MAX_EDGE
    has_exif = len(img.getexif()) > 0  # includes GPS
    has_xmp = bool(img.info.get("xmp") or img.info.get("XML:com.adobe.xmp"))
    return too_big or has_exif or has_xmp


def clean(path: pathlib.Path) -> bool:
    """Clean one file in place. Returns True if the file was changed."""
    with Image.open(path) as img:
        fmt = img.format
        if fmt not in {"JPEG", "PNG", "WEBP"} or not needs_cleaning(img):
            return False

        icc = img.info.get("icc_profile")  # colour profile is harmless: keep it
        fixed = ImageOps.exif_transpose(img)  # apply the phone's rotation flag
        fixed.thumbnail((MAX_EDGE, MAX_EDGE), Image.LANCZOS)

        options = {}
        if icc:
            options["icc_profile"] = icc
        if fmt == "JPEG":
            if fixed.mode not in ("RGB", "L"):
                fixed = fixed.convert("RGB")
            options.update(quality=QUALITY, optimize=True, progressive=True)
        elif fmt == "PNG":
            options.update(optimize=True)
        else:
            options.update(quality=QUALITY)

        # Nothing but pixels (and the colour profile) is written: no EXIF, no GPS, no XMP.
        tmp = path.with_name(path.name + ".tmp")
        fixed.save(tmp, format=fmt, **options)
    os.replace(tmp, path)
    return True


def thumb_path(photo: pathlib.Path) -> pathlib.Path:
    """thumbs/<full file name>.webp, e.g. thumbs/PHOTO-2026-12-14.jpg.webp"""
    return THUMBS / (photo.name + ".webp")


def make_thumb(photo: pathlib.Path) -> bool:
    """Write a small square preview for the gallery grid. Returns True if written."""
    target = thumb_path(photo)
    if target.exists() and target.stat().st_mtime >= photo.stat().st_mtime:
        return False
    with Image.open(photo) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        # Same centre crop the page shows (square tiles), at 2x for sharp phone screens.
        square = ImageOps.fit(img, (THUMB_EDGE, THUMB_EDGE), Image.LANCZOS)
        THUMBS.mkdir(exist_ok=True)
        tmp = target.with_name(target.name + ".tmp")
        square.save(tmp, format="WEBP", quality=THUMB_QUALITY, method=6)
    os.replace(tmp, target)
    return True


def main() -> int:
    changed, skipped, thumbs = [], [], []
    photos = []
    for path in sorted(IMAGES.iterdir()):
        if not path.is_file() or path.name.startswith(".") or path.suffix.lower() not in EXTENSIONS:
            continue
        try:
            if clean(path):
                changed.append(path.name)
            if make_thumb(path):
                thumbs.append(path.name)
            photos.append(path)
        except Exception as error:  # a broken file must not stop the others
            skipped.append(f"{path.name} ({error})")

    # Remove previews of photos that were deleted from images/.
    wanted = {thumb_path(p).name for p in photos}
    removed = []
    if THUMBS.exists():
        for old in THUMBS.iterdir():
            if old.is_file() and old.name not in wanted:
                old.unlink()
                removed.append(old.name)

    for name in changed:
        print(f"Cleaned: {name}")
    for name in thumbs:
        print(f"Preview made: {name}")
    for name in removed:
        print(f"Preview removed: {name}")
    for note in skipped:
        print(f"Skipped: {note}", file=sys.stderr)
    print(f"{len(changed)} cleaned, {len(thumbs)} previews made, {len(removed)} previews removed, {len(skipped)} skipped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
