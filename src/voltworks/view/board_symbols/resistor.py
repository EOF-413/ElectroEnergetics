"""Vector board symbol for a resistor."""

from voltworks.view.board_symbols.drawing import draw_polyline


def draw(
    center_x,
    center_y,
    size,
    color,
):
    width = max(1.2, size * 0.055)
    points = [
        (center_x - size / 2, center_y),
        (center_x - size * 0.34, center_y),
        (center_x - size * 0.25, center_y + size * 0.17),
        (center_x - size * 0.12, center_y - size * 0.17),
        (center_x, center_y + size * 0.17),
        (center_x + size * 0.12, center_y - size * 0.17),
        (center_x + size * 0.25, center_y + size * 0.17),
        (center_x + size * 0.34, center_y),
        (center_x + size / 2, center_y),
    ]
    draw_polyline(points, color, width)
