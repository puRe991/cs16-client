# UI-Vorschau

Rendert die UI von CS16Client aus den Dateien im Repository, ohne Engine und
ohne Spieldaten. Nuetzlich, um Touch-Layouts und Menue-Grafiken zu pruefen,
bevor man sie auf einem Geraet testet.

Diese Bilder sind **kein Ersatz fuer einen Test im Spiel**: die 3D-Ansicht,
das HUD und alles, was zur Laufzeit gezeichnet wird, fehlt. Zum Starten
braucht es weiterhin Xash3D FWGS und die eigenen `valve`- und
`cstrike`-Daten, siehe README im Wurzelverzeichnis.

## Voraussetzung

    pip install Pillow

## Aufruf

    python scripts/preview/render_touch.py docs/preview
    python scripts/preview/render_menu.py  docs/preview
    python scripts/preview/render_icons.py docs/preview

Die erzeugten Bilder liegen in `docs/preview`.

## Was die Skripte tun

### render_touch.py

Liest `touch_addbutton` aus den Presets in
`3rdparty/cs16client-extras/touch_presets` und setzt jeden Button mit seiner
echten Textur an seine echte Position. Die Koordinaten im Preset sind
normalisiert (0.0 bis 1.0), gerendert wird auf 1600x900.

* Blasse Icons sind Buttons mit gesetztem Hide-Flag, also Untermenues.
* Orange Rahmen sind Zonen ohne Textur: `_move` links, `_look` rechts, und
  die unsichtbare Flaeche fuer `touch_default/numbers.cfg`.

Ohne Argumente werden alle Presets gerendert, sonst die angegebenen:

    python scripts/preview/render_touch.py docs/preview psvita.cfg

### render_menu.py

Baut aus `3rdparty/cs16client-extras/gfx/shell`:

* `menu_main.png` - Hauptmenue aus `splash.bmp` und `btns_main.bmp`.
  Die Reihenfolge der Eintraege ist in `MAIN_MENU` im Skript gesetzt, nicht
  aus `mainui_cpp` gelesen; die Grafiken selbst sind unveraendert.
* `menu_buttons.png` - alle 71 Eintraege aus `btns_main.bmp`. Das Sheet hat
  je Eintrag drei Zustaende (normal, angewaehlt, gedrueckt) zu je 26 Pixel.
* `menu_shell.png` - alle `head_*` und `btn_*` Grafiken. Darunter die, die
  es im originalen CS 1.6 nicht gibt: `head_touch`, `head_touch_buttons`,
  `head_touch_options`, `head_gyro`, `head_gamepad`, `head_xhair`,
  `btn_touch_editor`, `btn_touch_reset`, `btn_gyro`, `btn_xhair`.

### render_icons.py

Kontaktabzug aller 50 Button-Grafiken aus
`3rdparty/cs16client-extras/touch/gfx`, mit Dateinamen beschriftet.
