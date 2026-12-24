"""Arcade rendering for the multimeter body, dial, display, and leads."""

from __future__ import annotations

import math

import arcade

from voltworks.view.font_style import UI_FONT_NAME
from voltworks.view.multimeter_geometry import (
    _MODE_ANGLES,
    _lead_points,
)

_RED = (225, 83, 73)
_BLACK = (39, 47, 50)
_BODY = (49, 62, 66)
_BODY_EDGE = (112, 132, 134)
_SCREEN = (183, 211, 172)
_SCREEN_TEXT = (30, 49, 39)


def draw_multimeter(
    layout,
    mode,
    reading,
    red_tip,
    black_tip,
    *,
    flow_time,
    selector_angle_degrees,
    selected,
    dragging_color=None,
    drag_cursor=None,
    lead_flow_directions=(0, 0),
):
    """Render the separate instrument, moving leads, selector, and display."""
    if dragging_color == "red" and drag_cursor is not None:
        red_tip = drag_cursor
    elif dragging_color == "black" and drag_cursor is not None:
        black_tip = drag_cursor

    _draw_lead(
        layout.red_terminal,
        red_tip,
        _RED,
        flow_time,
        lead_flow_directions[0],
    )
    _draw_lead(
        layout.black_terminal,
        black_tip,
        (115, 126, 127),
        flow_time + 0.5,
        lead_flow_directions[1],
    )

    x, y, width, height = layout.bounds
    arcade.draw_lbwh_rectangle_filled(*layout.bounds, _BODY)
    arcade.draw_lbwh_rectangle_outline(
        *layout.bounds,
        (238, 164, 73) if selected else _BODY_EDGE,
        border_width=2 if selected else 1,
    )
    arcade.draw_text(
        "VOLTWORKS  ·  DMM",
        x + width / 2,
        y + height - 16,
        (218, 229, 222),
        8,
        anchor_x="center",
        font_name=UI_FONT_NAME,
    )

    arcade.draw_lbwh_rectangle_filled(*layout.screen_bounds, _SCREEN)
    arcade.draw_lbwh_rectangle_outline(
        *layout.screen_bounds,
        (116, 146, 112),
        border_width=1,
    )
    arcade.draw_text(
        reading,
        layout.screen_bounds[0] + layout.screen_bounds[2] / 2,
        layout.screen_bounds[1] + layout.screen_bounds[3] / 2,
        _SCREEN_TEXT,
        13,
        bold=True,
        anchor_x="center",
        anchor_y="center",
        font_name=UI_FONT_NAME,
    )

    center_x, center_y = layout.dial_center
    radius = layout.dial_radius
    arcade.draw_circle_filled(center_x, center_y, radius + 8, (31, 42, 45))
    arcade.draw_circle_outline(
        center_x,
        center_y,
        radius + 8,
        _BODY_EDGE,
        border_width=1,
    )
    for dial_mode, angle in _MODE_ANGLES.items():
        angle_radians = math.radians(angle)
        label_x = center_x + math.cos(angle_radians) * radius * 0.78
        label_y = center_y + math.sin(angle_radians) * radius * 0.78
        label_color = (255, 195, 111) if dial_mode is mode else (200, 213, 208)
        arcade.draw_text(
            dial_mode.value,
            label_x,
            label_y,
            label_color,
            7,
            bold=dial_mode is mode,
            anchor_x="center",
            anchor_y="center",
            font_name=UI_FONT_NAME,
        )
    pointer_angle = math.radians(selector_angle_degrees)
    arcade.draw_circle_filled(center_x, center_y, radius * 0.31, (84, 100, 101))
    arcade.draw_line(
        center_x,
        center_y,
        center_x + math.cos(pointer_angle) * radius * 0.62,
        center_y + math.sin(pointer_angle) * radius * 0.62,
        (239, 169, 82),
        3,
    )
    arcade.draw_circle_filled(center_x, center_y, radius * 0.09, (239, 169, 82))

    _draw_terminal(layout.red_terminal, _RED)
    _draw_terminal(layout.black_terminal, (136, 148, 148))
    arcade.draw_text(
        "VΩ",
        layout.red_terminal[0],
        layout.red_terminal[1] + 7,
        (229, 232, 224),
        6,
        anchor_x="center",
        font_name=UI_FONT_NAME,
    )
    arcade.draw_text(
        "COM",
        layout.black_terminal[0],
        layout.black_terminal[1] + 7,
        (229, 232, 224),
        6,
        anchor_x="center",
        font_name=UI_FONT_NAME,
    )
    _draw_probe_tip(red_tip, _RED, flow_time)
    _draw_probe_tip(black_tip, (39, 47, 50), flow_time + 0.5)


def _draw_lead(
    start,
    end,
    color,
    time,
    flow_direction,
):
    points = _lead_points(start, end)
    for first, second in zip(points, points[1:]):
        arcade.draw_line(*first, *second, (27, 34, 36), 5)
        arcade.draw_line(*first, *second, color, 2)
    if flow_direction not in (-1, 1):
        return
    for pulse_index in range(3):
        progress = (time * 0.65 + pulse_index / 3) % 1.0
        if flow_direction < 0:
            progress = 1.0 - progress
        distance = progress * (len(points) - 1)
        segment_index = min(int(distance), len(points) - 2)
        fraction = distance - segment_index
        first = points[segment_index]
        second = points[segment_index + 1]
        center = (
            first[0] + (second[0] - first[0]) * fraction,
            first[1] + (second[1] - first[1]) * fraction,
        )
        arcade.draw_circle_filled(*center, 3.5, (255, 219, 139))
        direction_x = second[0] - first[0]
        direction_y = second[1] - first[1]
        if flow_direction < 0:
            direction_x = -direction_x
            direction_y = -direction_y
        direction_length = math.hypot(direction_x, direction_y) or 1.0
        unit_x = direction_x / direction_length
        unit_y = direction_y / direction_length
        tip = (center[0] + unit_x * 5, center[1] + unit_y * 5)
        base = (center[0] - unit_x * 3, center[1] - unit_y * 3)
        perpendicular = (-unit_y * 3, unit_x * 3)
        arcade.draw_triangle_filled(
            *tip,
            base[0] + perpendicular[0],
            base[1] + perpendicular[1],
            base[0] - perpendicular[0],
            base[1] - perpendicular[1],
            (255, 232, 166),
        )


def _draw_terminal(center, color):
    arcade.draw_circle_filled(*center, 7, (25, 32, 34))
    arcade.draw_circle_filled(*center, 4, color)
    arcade.draw_circle_outline(*center, 7, _BODY_EDGE, border_width=1)


def _draw_probe_tip(center, color, time):
    pulse_radius = 6.0 + (math.sin(time * 4.0) + 1.0) * 1.2
    arcade.draw_circle_outline(
        *center,
        pulse_radius,
        color,
        border_width=1,
    )
    arcade.draw_circle_filled(*center, 3.5, color)
