"""Visual feedback for lamps energized by the board simulation."""

import arcade


def draw_lamp_glow(
    center_x,
    center_y,
    radius,
    brightness=1.0,
):
    """Draw a soft amber halo scaled to the lamp's simulated brightness."""
    intensity = max(0.0, min(1.5, brightness))
    glow_radius = radius * (0.75 + intensity * 0.25)
    arcade.draw_circle_filled(
        center_x,
        center_y,
        glow_radius,
        (255, 192, 70, round(60 * intensity)),
    )
    arcade.draw_circle_outline(
        center_x,
        center_y,
        glow_radius * 0.82,
        (
            round(255 * intensity),
            round(min(255, 180 + 38 * intensity)),
            round(min(255, 65 + 50 * intensity)),
        ),
        border_width=max(1.0, radius * 0.06),
    )
