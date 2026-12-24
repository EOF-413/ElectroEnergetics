"""Vector board symbol for a diode."""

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
        center_y,
        center_x - size * 0.14,
        center_y,
        color,
        width,
    )
    arcade.draw_triangle_filled(
        center_x - size * 0.14,
        center_y - size * 0.27,
        center_x - size * 0.14,
        center_y + size * 0.27,
        center_x + size * 0.14,
        center_y,
        color,
    )
    arcade.draw_line(
        center_x + size * 0.18,
        center_y - size * 0.3,
        center_x + size * 0.18,
        center_y + size * 0.3,
        color,
        width * 1.5,
    )
    arcade.draw_line(
        center_x + size * 0.18,
        center_y,
        center_x + size / 2,
        center_y,
        color,
        width,
    )
