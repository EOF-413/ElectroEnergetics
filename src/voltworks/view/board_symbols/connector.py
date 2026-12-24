"""Vector board symbol for a board connector."""

import arcade


def draw(
    center_x,
    center_y,
    size,
    color,
):
    width = max(1.2, size * 0.055)
    body_width = size * 0.82
    body_height = size * 0.72
    arcade.draw_lbwh_rectangle_outline(
        center_x - body_width / 2,
        center_y - body_height / 2,
        body_width,
        body_height,
        color,
        border_width=width,
    )
    arcade.draw_line(
        center_x - size * 0.2,
        center_y + size * 0.06,
        center_x - size * 0.1,
        center_y + size * 0.16,
        color,
        width,
    )
    arcade.draw_line(
        center_x - size * 0.1,
        center_y + size * 0.16,
        center_x,
        center_y - size * 0.04,
        color,
        width,
    )
    arcade.draw_line(
        center_x,
        center_y - size * 0.04,
        center_x + size * 0.1,
        center_y + size * 0.06,
        color,
        width,
    )
    arcade.draw_line(
        center_x + size * 0.1,
        center_y + size * 0.06,
        center_x + size * 0.2,
        center_y - size * 0.14,
        color,
        width,
    )
    arcade.draw_line(
        center_x - size * 0.2,
        center_y - size * 0.18,
        center_x + size * 0.2,
        center_y - size * 0.18,
        color,
        width,
    )
