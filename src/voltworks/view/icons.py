"""Shared texture loading and crisp pixel-art icon rendering for editor views."""

from functools import cache
from pathlib import Path

import arcade

_CATALOG_ICON_DIRECTORY = Path(__file__).resolve().parents[1] / "assets" / "catalog_icons"


@cache
def _load_catalog_icon(name):
    path = _CATALOG_ICON_DIRECTORY / f"{name}.png"
    if not path.is_file():
        raise FileNotFoundError(f"Не найдена пиксельная иконка каталога: {path}")
    return arcade.load_texture(path)


def draw_icon(
    name,
    center_x,
    center_y,
    size,
):
    """Draw an application-owned UI icon with nearest filtering."""
    draw_catalog_icon(name, center_x, center_y, size)


def draw_catalog_icon(
    name,
    center_x,
    center_y,
    size,
):
    """Draw a custom pixel-art catalog sprite without smoothing."""
    arcade.draw_texture_rect(
        _load_catalog_icon(name),
        arcade.XYWH(center_x, center_y, size, size),
        pixelated=True,
    )
