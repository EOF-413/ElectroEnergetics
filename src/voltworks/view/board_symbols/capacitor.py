"""Vector board symbol for a capacitor."""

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
        center_x - size * 0.11,
        center_y,
        color,
        width,
    )
    arcade.draw_line(
        center_x + size * 0.11,
        center_y,
        center_x + size / 2,
        center_y,
        color,
        width,
    )
    for offset in (-0.11, 0.11):
        arcade.draw_line(
            center_x + size * offset,
            center_y - size * 0.32,
            center_x + size * offset,
            center_y + size * 0.32,
            color,
            width * 1.4,
        )
