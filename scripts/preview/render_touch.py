#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Rendert das On-Screen-Layout eines Touch-Presets als PNG.
# Die Buttons kommen mit ihren echten Koordinaten aus dem Preset und
# ihren echten Texturen aus cs16client-extras/touch/gfx.
#
# Aufruf: render_touch.py <ausgabeverzeichnis> [preset.cfg ...]
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXTRAS = os.path.join(ROOT, "3rdparty", "cs16client-extras")
PRESETS = os.path.join(EXTRAS, "touch_presets")

# touch_addbutton "name" "textur" "befehl" x1 y1 x2 y2 r g b a flags [rundung]
BUTTON = re.compile(
    r'touch_addbutton\s+"([^"]*)"\s+"([^"]*)"\s+"([^"]*)"\s+'
    r'([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+'
    r'(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)')

TOUCH_FL_HIDE = 1

WIDTH = 1600
HEIGHT = 900


def load_buttons(path):
    buttons = []

    for line in open(path, encoding="utf-8", errors="replace"):
        match = BUTTON.search(line)

        if not match:
            continue

        buttons.append({
            "name": match.group(1),
            "texture": match.group(2),
            "command": match.group(3),
            "box": [float(match.group(i)) for i in range(4, 8)],
            "flags": int(match.group(12)),
        })

    return buttons


def find_texture(name):
    if not name:
        return None

    for ext in (".png", ".tga", ""):
        path = os.path.join(EXTRAS, name + ext)

        if os.path.isfile(path):
            return path

    return None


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


def render(preset):
    buttons = load_buttons(os.path.join(PRESETS, preset))
    image = Image.new("RGBA", (WIDTH, HEIGHT), (26, 28, 32, 255))
    draw = ImageDraw.Draw(image)
    font = load_font(15)

    # angedeuteter Horizont, damit der Kontrast dem Spiel aehnelt
    draw.rectangle([0, 0, WIDTH, int(HEIGHT * 0.55)], fill=(72, 78, 88, 255))
    draw.rectangle([0, int(HEIGHT * 0.55), WIDTH, HEIGHT], fill=(48, 44, 38, 255))

    for button in buttons:
        x1, y1, x2, y2 = button["box"]
        left, top = int(x1 * WIDTH), int(y1 * HEIGHT)
        width = max(int(x2 * WIDTH) - left, 1)
        height = max(int(y2 * HEIGHT) - top, 1)
        hidden = bool(button["flags"] & TOUCH_FL_HIDE)
        texture = find_texture(button["texture"])

        if texture:
            sprite = Image.open(texture).convert("RGBA")
            sprite = sprite.resize((width, height), Image.LANCZOS)

            if hidden:
                # versteckte Buttons gehoeren zu Untermenues, nur andeuten
                alpha = sprite.getchannel("A").point(lambda v: int(v * 0.28))
                sprite.putalpha(alpha)

            image.alpha_composite(sprite, (left, top))
        else:
            # Zonen ohne Textur (_move, _look, unsichtbare Flaechen)
            color = (255, 190, 90, 70 if hidden else 190)
            draw.rectangle([left, top, left + width, top + height],
                           outline=color, width=2)
            draw.text((left + 10, top + 8), button["command"] or button["name"],
                      fill=color, font=font)

    return image, buttons


def main():
    out_dir = sys.argv[1]
    presets = sys.argv[2:] or sorted(os.listdir(PRESETS))

    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)

    for preset in presets:
        if not preset.endswith(".cfg"):
            continue

        image, buttons = render(preset)
        out = os.path.join(out_dir, "touch_%s.png" % os.path.splitext(preset)[0])
        image.convert("RGB").save(out, optimize=True)
        print("%s (%d Buttons)" % (out, len(buttons)))


if __name__ == "__main__":
    main()
