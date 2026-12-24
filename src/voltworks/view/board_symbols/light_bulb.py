"""Vector board symbol for a light bulb."""

import arcade


def draw(
    center_x,
    center_y,
    size,
    color,
):
    width = max(1.2, size * 0.055)
    arcade.draw_circle_outline(
        center_x,
        center_y + size * 0.06,
        size * 0.26,
        color,
        border_width=width,
    )
    arcade.draw_line(
        center_x - size * 0.13,
        center_y - size * 0.08,
        center_x + size * 0.13,
        center_y + size * 0.2,
        color,
        width,
    )
    arcade.draw_line(
        center_x - size * 0.13,
        center_y + size * 0.2,
        center_x + size * 0.13,
        center_y - size * 0.08,
        color,
        width,
    )
    arcade.draw_line(
        center_x - size * 0.11,
        center_y - size * 0.22,
        center_x + size * 0.11,
        center_y - size * 0.22,
        color,
        width,
    )
