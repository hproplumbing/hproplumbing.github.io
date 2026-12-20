#!/usr/bin/env python3
"""Clean every photo in images/ so it is safe and light to publish.

For each picture that needs it, this:
  * removes hidden metadata, above all the GPS location of the job site
    (also camera model, timestamps, and similar),
  * rotates it the right way up (phones often store sideways photos with a flag),
  * shrinks it so the longest side is at most 1600 pixels.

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


def main() -> int:
    changed, skipped = [], []
    for path in sorted(IMAGES.iterdir()):
        if not path.is_file() or path.name.startswith(".") or path.suffix.lower() not in EXTENSIONS:
            continue
        try:
            if clean(path):
                changed.append(path.name)
        except Exception as error:  # a broken file must not stop the others
            skipped.append(f"{path.name} ({error})")

    for name in changed:
        print(f"Cleaned: {name}")
    for note in skipped:
        print(f"Skipped: {note}", file=sys.stderr)
    print(f"{len(changed)} cleaned, {len(skipped)} skipped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
