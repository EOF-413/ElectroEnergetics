"""Typography shared by all text rendered in the editor."""

import pyglet.font

_FONT_CANDIDATES = (
    "Segoe UI",
    "Arial",
    "DejaVu Sans",
    "Liberation Sans",
    "Helvetica",
)
UI_FONT_NAME = next(
    (name for name in _FONT_CANDIDATES if pyglet.font.have_font(name)),
    "sans-serif",
)
CATEGORY_FONT_SIZE = 9
