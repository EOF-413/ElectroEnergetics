"""Vector board symbol for a PNP transistor."""

from voltworks.view.board_symbols.transistor_common import draw_transistor


def draw(
    center_x,
    center_y,
    size,
    color,
):
    draw_transistor(center_x, center_y, size, color, outward=False)
