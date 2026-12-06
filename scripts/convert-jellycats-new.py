#!/usr/bin/env python3
"""Rename the 2026-12-06 shoot in src/public/img/jellycats_new/ into the gallery.

Each cat was shot three ways and exported from Lightroom as
  NNNN.jpg (portrait), NNNN-Duplicate.jpg (landscape), NNNN-Duplicate-Duplicate.jpg (square)
plus a few singles. For every file this writes
  img/jellycats/<name>.jpg          full res copy (gitignored, synced to S3 by publish.sh)
  img/jellycats/thumbs/<name>.webp  800px wide (committed)

  python3 scripts/convert-jellycats-new.py
"""
import os, shutil, sys
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None
SRC = sys.argv[1] if len(sys.argv) > 1 else "src/public/img/jellycats_new"
DST = "src/public/img/jellycats"
THUMBS = os.path.join(DST, "thumbs")

SETS = {  # number -> slug; gets _p, _l, _s
    "0023": "bear_bizzlestomp",
    "0027": "carp_2",
    "0030": "dog_corgi",
    "0034": "forest_raccoon",
    "0036": "gargoyle",
    "0039": "yeti",
    "0042": "watermelon",
    "0044": "bat",
    "0045": "bird_pelican",
    "0046": "bunny_blossom_cream",
    "0047": "bunny_blossom_beige",
    "0048": "bunny_lavendar_2",
    "0049": "bunny_blossom_blush",
    "0051": "bunny_yummy",
}
SINGLES = {
    "0018": "bear_bizzlestomp_peek",
    "0031": "bear_bizzlestomp_p2",
    "0055": "bunny_yummy_close",
    "0113": "bunny_warren_l",
    "0118": "bunny_warren_pile",
    "0130": "bunny_warren_close",
    # 0042's "square" came out portrait, so it's a second portrait
    "0042-Duplicate-Duplicate": "watermelon_p2",
}
SUFFIX = {"": "p", "-Duplicate": "l", "-Duplicate-Duplicate": "s"}

os.makedirs(THUMBS, exist_ok=True)
for f in sorted(os.listdir(SRC)):
    if not f.endswith(".jpg"):
        continue
    key = f.removeprefix("2026-12-06 Jellycats").removesuffix(".jpg")
    num, var = key[:4], key[4:]
    name = SINGLES.get(key) or SINGLES.get(num if not var else "") or (
        f"{SETS[num]}_{SUFFIX[var]}" if num in SETS else None)
    if not name:
        sys.exit(f"no name for {f}")
    shutil.copyfile(os.path.join(SRC, f), os.path.join(DST, name + ".jpg"))
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, f))).convert("RGB")
    im.thumbnail((800, 10_000), Image.LANCZOS)
    im.save(os.path.join(THUMBS, name + ".webp"), quality=82, method=6)
    print(f"{f} -> {name}.jpg  {im.size}")
