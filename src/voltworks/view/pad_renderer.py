"""Render plated component contacts on both board layers."""

import arcade

from voltworks.model.board import Board


def draw_board_pads(
    components,
    catalog,
    origin,
    cell_size,
):
    """Draw every pad regardless of the layer containing its component."""
    for item in components:
        spec = catalog.get(item.component_id)
        if spec is None:
            continue
        for pad in spec.pads:
            pad_x, pad_y = Board.pad_position(item, pad, spec)
            draw_contact_pad(
                origin[0] + (pad_x + 0.5) * cell_size,
                origin[1] + (pad_y + 0.5) * cell_size,
                cell_size,
            )


def draw_contact_pad(center_x, center_y, cell_size):
    """Draw a high-contrast plated-through contact marker."""
    outer_radius = max(3.5, cell_size * 0.2)
    pad_radius = max(2.5, cell_size * 0.14)
    hole_radius = max(1.0, cell_size * 0.045)
    arcade.draw_circle_filled(
        center_x,
        center_y,
        outer_radius,
        (14, 24, 24),
    )
    arcade.draw_circle_filled(
        center_x,
        center_y,
        pad_radius,
        (246, 202, 106),
    )
    arcade.draw_circle_filled(
        center_x,
        center_y,
        hole_radius,
        (89, 61, 34),
    )
