"""Electrical behavior for the board diode."""

from .base import ComponentProfile

PROFILE = ComponentProfile(
    "Эквивалент 1 кОм; падение 0,7 В и нелинейность не моделируются.",
    resistance_ohm=1_000.0,
    max_current_a=1.0,
)


def resistance_ohm(_item):
    return PROFILE.resistance_ohm
