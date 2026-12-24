"""Small vector primitives shared by the per-component board symbols."""

import math

import arcade


def draw_polyline(
    points,
    color,
    width,
):
    for start, end in zip(points, points[1:]):
        arcade.draw_line(*start, *end, color, width)


def draw_arrow(
    start,
    end,
    color,
    width,
    *,
    outward,
):
    arcade.draw_line(*start, *end, color, width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    if not outward:
        angle += math.pi
    length = max(3.0, width * 3)
    tip_x, tip_y = end
    first = (
        tip_x - length * math.cos(angle - 0.5),
        tip_y - length * math.sin(angle - 0.5),
    )
    second = (
        tip_x - length * math.cos(angle + 0.5),
        tip_y - length * math.sin(angle + 0.5),
    )
    arcade.draw_triangle_filled(
        tip_x,
        tip_y,
        *first,
        *second,
        color,
    )
