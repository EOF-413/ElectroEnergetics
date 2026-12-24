"""Vector board symbol for a push button."""

import arcade


def draw(
    center_x,
    center_y,
    size,
    color,
):
    width = max(1.2, size * 0.055)
    arcade.draw_line(
        center_x - size / 2,
        center_y - size * 0.15,
        center_x - size * 0.14,
        center_y - size * 0.15,
        color,
        width,
    )
    arcade.draw_line(
        center_x + size * 0.14,
        center_y - size * 0.15,
        center_x + size / 2,
        center_y - size * 0.15,
        color,
        width,
    )
    arcade.draw_line(
        center_x - size * 0.14,
        center_y - size * 0.15,
        center_x + size * 0.14,
        center_y + size * 0.2,
        color,
        width,
    )
    arcade.draw_line(
        center_x,
        center_y + size * 0.2,
        center_x,
        center_y + size * 0.36,
        color,
        width,
    )
