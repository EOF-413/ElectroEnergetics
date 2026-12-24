"""Vector board symbol for a switch."""

import arcade


def draw(
    center_x,
    center_y,
    size,
    color,
    switch_on=False,
):
    width = max(1.2, size * 0.055)
    left_x = center_x - size * 0.42
    right_x = center_x + size * 0.42
    arcade.draw_circle_filled(left_x, center_y, width * 1.4, color)
    arcade.draw_circle_filled(right_x, center_y, width * 1.4, color)
    if switch_on:
        arcade.draw_line(left_x, center_y, right_x, center_y, color, width)
    else:
        arcade.draw_line(
            left_x,
            center_y,
            center_x + size * 0.1,
            center_y + size * 0.24,
            color,
            width,
        )
