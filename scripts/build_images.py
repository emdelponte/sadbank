"""Prepare SAD images for the site.

For every original image dropped in imgs/ (png, jpg, jpeg, gif, tif, bmp):
  - writes imgs/<name>.webp (longest side up to 1400 px)
  - removes the original, so the repository stays small
For every imgs/*.webp without a thumbnail (or just converted):
  - writes thumbs/<name>.webp (longest side up to 360 px)

Run from the repository root:  python scripts/build_images.py
Needs Pillow:  pip install pillow
"""
from pathlib import Path
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
IMGS, THUMBS = ROOT / "imgs", ROOT / "thumbs"
ORIGINAL = {".png", ".jpg", ".jpeg", ".gif", ".tif", ".tiff", ".bmp", ".pgn"}


def flat(im):
    """RGB on a white background (diagrams with transparency stay readable)."""
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[3])
        return bg
    return im.convert("RGB")


def save(im, out, size, quality):
    im = im.copy()
    im.thumbnail((size, size))
    im.save(out, "WEBP", quality=quality, method=6)


THUMBS.mkdir(exist_ok=True)
made, fresh = [], set()
for f in sorted(IMGS.iterdir()):
    if f.suffix.lower() not in ORIGINAL:
        continue
    with Image.open(f) as im:
        im.load()
        save(flat(im), IMGS / (f.stem + ".webp"), 1400, 78)
    f.unlink()
    fresh.add(f.stem)
    made.append(f.name)

for f in sorted(IMGS.glob("*.webp")):
    t = THUMBS / f.name
    if t.exists() and f.stem not in fresh:
        continue
    with Image.open(f) as im:
        save(flat(im), t, 360, 72)
    made.append("thumbs/" + f.name)

print(f"{len(made)} file(s) written:", *made, sep="\n  ")
