"""Multimeter layout geometry, probe hit-testing, and reading helpers."""

from __future__ import annotations

import math
from dataclasses import dataclass

from voltworks.model.instruments import BoardProbe, MainsProbe, MultimeterMode
from voltworks.view.hit_testing import point_in_bounds

Bounds = tuple[float, float, float, float]
Point = tuple[float, float]
_MODE_ANGLES = {
    MultimeterMode.DC_VOLTAGE: 162.0,
    MultimeterMode.AC_VOLTAGE: 90.0,
    MultimeterMode.DC_CURRENT: 18.0,
    MultimeterMode.RESISTANCE: -54.0,
    MultimeterMode.CONTINUITY: -126.0,
}


@dataclass(frozen=True)
class MultimeterLayout:
    bounds: Bounds
    panel_bounds: Bounds
    dial_center: Point
    dial_radius: float
    red_terminal: Point
    black_terminal: Point
    red_home: Point
    black_home: Point
    screen_bounds: Bounds


def calculate_multimeter_layout(
    panel_bounds,
    scale=1.0,
):
    """Compute a responsive meter body and lead positions inside a panel."""
    x, y, width, height = panel_bounds
    body_width = min(222 * scale, max(150 * scale, width - 18 * scale))
    body_height = min(352 * scale, max(250 * scale, height - 150 * scale))
    body_x = x + (width - body_width) / 2
    body_y = y + height - body_height - 118 * scale
    bounds = (body_x, body_y, body_width, body_height)
    dial_radius = min(body_width * 0.29, body_height * 0.22)
    dial_center = (body_x + body_width / 2, body_y + body_height * 0.46)
    red_terminal = (body_x + body_width * 0.34, body_y + 20 * scale)
    black_terminal = (body_x + body_width * 0.66, body_y + 20 * scale)
    red_home = (body_x + 35 * scale, y + 27 * scale)
    black_home = (body_x + body_width - 35 * scale, y + 27 * scale)
    screen_bounds = (
        body_x + 14 * scale,
        body_y + body_height - 52 * scale,
        body_width - 28 * scale,
        34 * scale,
    )
    return MultimeterLayout(
        bounds,
        panel_bounds,
        dial_center,
        dial_radius,
        red_terminal,
        black_terminal,
        red_home,
        black_home,
        screen_bounds,
    )


def probe_location_at(
    x,
    y,
    board_cell,
    layer,
    socket_bounds,
):
    """Resolve a dropped lead to a grid cell or one exposed socket terminal."""
    if board_cell is not None:
        return BoardProbe(layer, *board_cell)
    for socket_index in range(3):
        bounds = socket_bounds.get(f"power-socket-{socket_index}")
        if bounds is None or not point_in_bounds(bounds, x, y):
            continue
        terminal_index = 0 if x < bounds[0] + bounds[2] / 2 else 1
        return MainsProbe(socket_index, terminal_index)
    return None


def probe_tip_position(
    location,
    *,
    home,
    grid_origin,
    cell_size,
    socket_bounds,
):
    """Map a model-side probe location to its current screen coordinate."""
    if isinstance(location, BoardProbe):
        return (
            grid_origin[0] + (location.x + 0.5) * cell_size,
            grid_origin[1] + (location.y + 0.5) * cell_size,
        )
    if isinstance(location, MainsProbe):
        bounds = socket_bounds.get(f"power-socket-{location.socket_index}")
        if bounds is not None:
            offset = -bounds[2] * 0.2 if location.terminal_index == 0 else bounds[2] * 0.2
            return (
                bounds[0] + bounds[2] / 2 + offset,
                bounds[1] + bounds[3] / 2,
            )
    return home


def probe_handle_at(
    x,
    y,
    red_tip,
    black_tip,
):
    """Return which visible probe handle is close enough to drag."""
    for color, point in (("red", red_tip), ("black", black_tip)):
        if math.dist((x, y), point) <= 14.0:
            return color
    return None


def probe_lead_at(
    layout,
    x,
    y,
    red_tip,
    black_tip,
):
    """Hit-test both visible lead curves, including their free probe tips."""
    for color, start, end in (
        ("red", layout.red_terminal, red_tip),
        ("black", layout.black_terminal, black_tip),
    ):
        if math.dist((x, y), end) <= 12.0:
            return color
        points = _lead_points(start, end)
        for first, second in zip(points, points[1:]):
            if _distance_to_segment((x, y), first, second) <= 7.0:
                return color
    return None


def point_on_meter(layout, x, y):
    return point_in_bounds(layout.bounds, x, y)


def point_on_dial(layout, x, y):
    return math.dist((x, y), layout.dial_center) <= layout.dial_radius * 1.25


def selector_angle_for_mode(mode):
    return _MODE_ANGLES[mode]


def lead_flow_directions(red_voltage, black_voltage):
    """Return lead pulse directions for the measured red-minus-black polarity."""
    if red_voltage > black_voltage:
        return -1, 1
    if red_voltage < black_voltage:
        return 1, -1
    return 0, 0


def mode_at_point(
    layout,
    x,
    y,
):
    """Return the nearest labelled selector mode, excluding its center."""
    dx = x - layout.dial_center[0]
    dy = y - layout.dial_center[1]
    if math.hypot(dx, dy) < layout.dial_radius * 0.3:
        return None
    angle = math.degrees(math.atan2(dy, dx))
    return min(
        _MODE_ANGLES,
        key=lambda mode: abs((angle - _MODE_ANGLES[mode] + 180.0) % 360.0 - 180.0),
    )


def _lead_points(start, end):
    control_one = (start[0], start[1] - 48.0)
    control_two = (end[0], end[1] + 50.0)
    points = []
    for index in range(25):
        t = index / 24
        inverse = 1.0 - t
        point_x = (
            inverse**3 * start[0]
            + 3 * inverse**2 * t * control_one[0]
            + 3 * inverse * t**2 * control_two[0]
            + t**3 * end[0]
        )
        point_y = (
            inverse**3 * start[1]
            + 3 * inverse**2 * t * control_one[1]
            + 3 * inverse * t**2 * control_two[1]
            + t**3 * end[1]
        )
        points.append((point_x, point_y))
    return points


def _distance_to_segment(point, start, end):
    delta_x = end[0] - start[0]
    delta_y = end[1] - start[1]
    length_squared = delta_x**2 + delta_y**2
    if length_squared == 0:
        return math.dist(point, start)
    progress = ((point[0] - start[0]) * delta_x + (point[1] - start[1]) * delta_y) / length_squared
    progress = min(1.0, max(0.0, progress))
    closest = (
        start[0] + progress * delta_x,
        start[1] + progress * delta_y,
    )
    return math.dist(point, closest)
