"""Shared primitives for the separate transistor board symbols."""

import arcade

from voltworks.view.board_symbols.drawing import draw_arrow


def draw_transistor(
    center_x,
    center_y,
    size,
    color,
    *,
    outward,
):
    width = max(1.2, size * 0.055)
    base_x = center_x - size * 0.13
    junction_x = center_x + size * 0.1
    arcade.draw_circle_outline(
        center_x + size * 0.06,
        center_y,
        size * 0.31,
        color,
        border_width=width,
    )
    arcade.draw_line(
        base_x,
        center_y - size * 0.3,
        base_x,
        center_y + size * 0.3,
        color,
        width,
    )
    arcade.draw_line(
        base_x - size * 0.325,
        center_y,
        base_x,
        center_y,
        color,
        width,
    )
    collector = (center_x + size * 0.35, center_y + size * 0.35)
    emitter = (center_x + size * 0.35, center_y - size * 0.35)
    arcade.draw_line(
        junction_x,
        center_y + size * 0.08,
        *collector,
        color,
        width,
    )
    draw_arrow(
        (junction_x, center_y - size * 0.08),
        emitter,
        color,
        width,
        outward=outward,
    )
