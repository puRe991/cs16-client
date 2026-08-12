#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Rendert die Menue-Grafiken aus cs16client-extras/gfx/shell:
#   menu_main.png   - Hauptmenue (Splash + Buttons im Originalstil)
#   menu_buttons.png - alle Eintraege aus btns_main.bmp
#   menu_shell.png  - Ueberschriften und die CS16Client-eigenen Buttons
#
# Die Reihenfolge der Hauptmenue-Eintraege ist hier gesetzt, nicht aus
# mainui_cpp gelesen - die Grafiken selbst sind unveraendert.
#
# Aufruf: render_menu.py <ausgabeverzeichnis>
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHELL = os.path.join(ROOT, "3rdparty", "cs16client-extras", "gfx", "shell")

BUTTON_WIDTH = 156
BUTTON_HEIGHT = 26
BUTTON_STATES = 3  # normal, angewaehlt, gedrueckt

SCALE = 2
SPLASH_WIDTH = 640
SPLASH_HEIGHT = 480

# Eintrag im Hauptmenue: (Index in btns_main.bmp, Zustand)
MAIN_MENU = [(1, 0), (2, 0), (3, 1), (8, 0), (30, 0),
             (4, 0), (5, 0), (6, 0), (7, 0)]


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


def button(sheet, index, state=0):
    top = (index * BUTTON_STATES + state) * BUTTON_HEIGHT
    return sheet.crop((0, top, BUTTON_WIDTH, top + BUTTON_HEIGHT))


def keyed(sprite):
    # Das Sheet hat schwarzen Hintergrund, der im Menue transparent ist.
    sprite = sprite.convert("RGBA")
    pixels = sprite.load()

    for y in range(sprite.height):
        for x in range(sprite.width):
            r, g, b, _ = pixels[x, y]
            level = max(r, g, b)
            pixels[x, y] = (r, g, b, level * 3 if level < 85 else 255)

    return sprite


def render_main(out_dir):
    sheet = Image.open(os.path.join(SHELL, "btns_main.bmp")).convert("RGB")
    splash = Image.open(os.path.join(SHELL, "splash.bmp")).convert("RGB")

    width, height = SPLASH_WIDTH * SCALE, SPLASH_HEIGHT * SCALE
    image = splash.resize((width, height), Image.LANCZOS).convert("RGBA")

    # linke Seite abdunkeln, damit die Schrift lesbar bleibt
    image.alpha_composite(
        Image.new("RGBA", (int(width * 0.42), height), (0, 0, 0, 90)), (0, 0))

    x, y = 28 * SCALE, 150 * SCALE

    for index, state in MAIN_MENU:
        sprite = keyed(button(sheet, index, state)).resize(
            (BUTTON_WIDTH * SCALE, BUTTON_HEIGHT * SCALE), Image.NEAREST)
        image.alpha_composite(sprite, (x, y))
        y += 30 * SCALE

    out = os.path.join(out_dir, "menu_main.png")
    image.convert("RGB").save(out, optimize=True)
    print(out)


def render_buttons(out_dir):
    sheet = Image.open(os.path.join(SHELL, "btns_main.bmp")).convert("RGB")
    count = sheet.height // (BUTTON_HEIGHT * BUTTON_STATES)

    columns, pad = 6, 6
    rows = int(math.ceil(float(count) / columns))
    image = Image.new("RGB",
                      (columns * (BUTTON_WIDTH + pad) + pad,
                       rows * (BUTTON_HEIGHT + pad) + pad), (20, 20, 20))

    for i in range(count):
        image.paste(button(sheet, i),
                    (pad + (i % columns) * (BUTTON_WIDTH + pad),
                     pad + (i // columns) * (BUTTON_HEIGHT + pad)))

    image = image.resize((image.width * 2, image.height * 2), Image.NEAREST)
    out = os.path.join(out_dir, "menu_buttons.png")
    image.save(out, optimize=True)
    print("%s (%d Eintraege)" % (out, count))


def render_shell(out_dir):
    names = sorted(f for f in os.listdir(SHELL)
                   if f.startswith(("head_", "btn_")) and f.endswith(".bmp"))

    cell_width, pad, label = 300, 12, 20
    tiles = []

    for name in names:
        sprite = Image.open(os.path.join(SHELL, name)).convert("RGB")
        height = max(int(sprite.height * cell_width / float(sprite.width)), 1)
        tiles.append((name, sprite.resize((cell_width, height), Image.LANCZOS)))

    columns = 4
    cell_height = max(sprite.height for _, sprite in tiles)
    rows = int(math.ceil(float(len(tiles)) / columns))
    image = Image.new("RGB",
                      (columns * (cell_width + pad) + pad,
                       rows * (cell_height + pad + label) + pad), (18, 19, 22))
    draw = ImageDraw.Draw(image)
    font = load_font(13)

    for i, (name, sprite) in enumerate(tiles):
        x = pad + (i % columns) * (cell_width + pad)
        y = pad + (i // columns) * (cell_height + pad + label)
        image.paste(sprite, (x, y + (cell_height - sprite.height) // 2))
        draw.text((x, y + cell_height + 3), name[:-4],
                  fill=(185, 190, 200), font=font)

    out = os.path.join(out_dir, "menu_shell.png")
    image.save(out, optimize=True)
    print(out)


def main():
    out_dir = sys.argv[1]

    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)

    render_main(out_dir)
    render_buttons(out_dir)
    render_shell(out_dir)


if __name__ == "__main__":
    main()
