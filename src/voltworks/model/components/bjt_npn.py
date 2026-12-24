"""Electrical behavior for the NPN transistor."""

from .base import ComponentProfile

PROFILE = ComponentProfile(
    "Эквивалент 1 МОм; Vce max 30 В, Ic max 0,5 А; переходы не моделируются.",
    resistance_ohm=1_000_000.0,
    max_current_a=0.5,
)


def resistance_ohm(_item):
    return PROFILE.resistance_ohm
