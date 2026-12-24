"""Visual condition overlays for damaged board components."""

import math

import arcade

from voltworks.view.font_style import UI_FONT_NAME


def draw_break_countdown(
    center_x,
    center_y,
    radius,
    remaining_seconds,
):
    """Show a segmented countdown ring while the failure animation is active."""
    segment_count = 32
    visible_count = math.ceil(segment_count * min(1.0, max(0.0, remaining_seconds / 5.0)))
    for segment in range(visible_count):
        angle = math.pi / 2 - math.tau * segment / segment_count
        point_x = center_x + math.cos(angle) * radius
        point_y = center_y + math.sin(angle) * radius
        arcade.draw_circle_filled(point_x, point_y, max(1.5, radius * 0.035), (239, 76, 66))


def draw_broken_component(
    center_x,
    center_y,
    size,
):
    """Overlay burn marks and a jagged fracture on a failed component."""
    scorch = (34, 27, 25, 205)
    crack = (225, 73, 62)
    arcade.draw_circle_filled(
        center_x,
        center_y,
        max(4.0, size * 0.24),
        scorch,
    )
    width = max(1.5, size * 0.045)
    points = (
        (center_x - size * 0.27, center_y + size * 0.24),
        (center_x - size * 0.08, center_y + size * 0.07),
        (center_x - size * 0.16, center_y - size * 0.04),
        (center_x + size * 0.03, center_y - size * 0.13),
        (center_x - size * 0.01, center_y - size * 0.29),
        (center_x + size * 0.23, center_y - size * 0.34),
    )
    for first, second in zip(points, points[1:]):
        arcade.draw_line(*first, *second, crack, width)
    arcade.draw_line(
        center_x + size * 0.04,
        center_y - size * 0.13,
        center_x + size * 0.24,
        center_y + size * 0.08,
        crack,
        width,
    )


def draw_broken_multimeter(
    bounds,
    remaining_seconds,
):
    """Cover the damaged meter and show its replacement countdown."""
    x, y, width, height = bounds
    center_x = x + width / 2
    center_y = y + height / 2
    arcade.draw_lbwh_rectangle_filled(
        x + 2,
        y + 2,
        width - 4,
        height - 4,
        (31, 24, 25, 235),
    )
    arcade.draw_lbwh_rectangle_outline(
        *bounds,
        (225, 73, 62),
        border_width=3,
    )
    draw_broken_component(center_x, center_y, min(width, height) * 0.55)
    draw_break_countdown(
        center_x,
        center_y,
        min(width, height) * 0.4,
        remaining_seconds,
    )
    arcade.draw_text(
        "СГОРЕЛ",
        center_x,
        center_y,
        (255, 150, 126),
        12,
        bold=True,
        anchor_x="center",
        anchor_y="center",
        font_name=UI_FONT_NAME,
    )
