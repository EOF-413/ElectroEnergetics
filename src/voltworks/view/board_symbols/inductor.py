"""Vector board symbol for an inductor."""

import math

from voltworks.view.board_symbols.drawing import draw_polyline


def draw(
    center_x,
    center_y,
    size,
    color,
):
    width = max(1.2, size * 0.055)
    points = [
        (
            center_x - size / 2 + index * size / 20,
            center_y + math.sin(index * math.pi / 5) * size * 0.18,
        )
        for index in range(21)
    ]
    draw_polyline(points, color, width)
