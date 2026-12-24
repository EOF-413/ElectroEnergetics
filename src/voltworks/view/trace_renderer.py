"""Draw persisted board traces for both editor views."""

import math
from itertools import pairwise

import arcade

from voltworks.model.board import BACK_LAYER

FRONT_TRACE_COLOR = (225, 156, 74)
BACK_TRACE_COLOR = (115, 163, 222)


def draw_board_traces(
    traces,
    active_layer,
    origin,
    cell_size,
):
    """Render orthogonal copper paths on the active board layer."""
    for trace in traces:
        if trace.layer != active_layer:
            continue
        color = BACK_TRACE_COLOR if trace.layer == BACK_LAYER else FRONT_TRACE_COLOR
        thickness = max(2.5, cell_size * 0.14)
        centers = [
            (
                origin[0] + (x + 0.5) * cell_size,
                origin[1] + (y + 0.5) * cell_size,
            )
            for x, y in trace.points
        ]
        for start, end in pairwise(centers):
            arcade.draw_line(*start, *end, color, thickness)

        junctions = {0, len(centers) - 1}
        for index in range(1, len(centers) - 1):
            before = trace.points[index - 1]
            current = trace.points[index]
            after = trace.points[index + 1]
            if (
                current[0] - before[0],
                current[1] - before[1],
            ) != (
                after[0] - current[0],
                after[1] - current[1],
            ):
                junctions.add(index)
        for index in junctions:
            arcade.draw_circle_filled(
                *centers[index],
                thickness / 2,
                color,
            )


def draw_current_bubbles(
    path,
    origin,
    cell_size,
    elapsed_seconds,
    clamp_position,
):
    """Animate visible current pulses from the positive source to the negative return."""
    if len(path) < 2 or clamp_position not in path:
        return

    for index in range(4):
        progress = (elapsed_seconds * 0.8 + index / 4) % 1
        distance = progress * (len(path) - 1)
        segment_index = min(int(distance), len(path) - 2)
        fraction = distance - segment_index
        start = path[segment_index]
        end = path[segment_index + 1]
        grid_x = start[0] + (end[0] - start[0]) * fraction
        grid_y = start[1] + (end[1] - start[1]) * fraction
        center = (
            origin[0] + (grid_x + 0.5) * cell_size,
            origin[1] + (grid_y + 0.5) * cell_size,
        )
        radius = max(2.0, cell_size * 0.11)
        arcade.draw_circle_filled(
            center[0],
            center[1],
            radius,
            (130, 232, 197),
        )
        arcade.draw_circle_filled(
            center[0] - radius * 0.25,
            center[1] + radius * 0.3,
            max(0.8, radius * 0.22),
            (237, 255, 237),
        )


def draw_probe_current_path(
    path,
    origin,
    cell_size,
    elapsed_seconds,
):
    """Animate current pulses from the red probe toward the black probe."""
    if len(path) < 2:
        return
    segment_lengths = [math.dist(start, end) for start, end in pairwise(path)]
    total_length = sum(segment_lengths)
    if total_length <= 0:
        return

    for pulse_index in range(5):
        progress = (elapsed_seconds * 0.7 + pulse_index / 5) % 1.0
        remaining = progress * total_length
        for segment_index, segment_length in enumerate(segment_lengths):
            if remaining <= segment_length or segment_index == len(segment_lengths) - 1:
                start = path[segment_index]
                end = path[segment_index + 1]
                fraction = remaining / segment_length if segment_length else 0.0
                grid_x = start[0] + (end[0] - start[0]) * fraction
                grid_y = start[1] + (end[1] - start[1]) * fraction
                center = (
                    origin[0] + (grid_x + 0.5) * cell_size,
                    origin[1] + (grid_y + 0.5) * cell_size,
                )
                radius = max(2.0, cell_size * 0.11)
                arcade.draw_circle_filled(
                    *center,
                    radius,
                    (241, 168, 83),
                )
                arcade.draw_circle_filled(
                    center[0] - radius * 0.24,
                    center[1] + radius * 0.3,
                    max(0.8, radius * 0.22),
                    (255, 240, 207),
                )
                break
            remaining -= segment_length
