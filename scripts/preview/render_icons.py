#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Kontaktabzug aller Touch-Button-Grafiken aus cs16client-extras/touch/gfx.
#
# Aufruf: render_icons.py <ausgabeverzeichnis>
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GFX = os.path.join(ROOT, "3rdparty", "cs16client-extras", "touch", "gfx")

COLUMNS = 8
CELL = 128
PAD = 14
LABEL = 22


def load_font(size):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/Library/Fonts/Arial.ttf",
    ]

    for path in candidates:
        if os.path.isfile(path):
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


def main():
    out_dir = sys.argv[1]

    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)

    files = sorted(glob.glob(os.path.join(GFX, "*.png")))
    rows = (len(files) + COLUMNS - 1) // COLUMNS

    image = Image.new("RGBA",
                      (COLUMNS * (CELL + PAD) + PAD,
                       rows * (CELL + PAD + LABEL) + PAD), (24, 26, 30, 255))
    draw = ImageDraw.Draw(image)
    font = load_font(13)

    for i, path in enumerate(files):
        x = PAD + (i % COLUMNS) * (CELL + PAD)
        y = PAD + (i // COLUMNS) * (CELL + PAD + LABEL)
        sprite = Image.open(path).convert("RGBA").resize((CELL, CELL), Image.LANCZOS)
        image.alpha_composite(sprite, (x, y))

        name = os.path.basename(path)[:-4]
        offset = (CELL - draw.textlength(name, font=font)) / 2
        draw.text((x + offset, y + CELL + 4), name,
                  fill=(190, 195, 205, 255), font=font)

    out = os.path.join(out_dir, "touch_icons.png")
    image.convert("RGB").save(out, optimize=True)
    print("%s (%d Icons)" % (out, len(files)))


if __name__ == "__main__":
    main()
