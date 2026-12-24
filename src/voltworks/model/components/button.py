"""Electrical behavior for the board button."""

from .base import ComponentProfile

PROFILE = ComponentProfile(
    "1 МОм (разомкнута); предел контактов 0,5 А.",
    resistance_ohm=1_000_000.0,
    max_current_a=0.5,
)


def resistance_ohm(_item):
    return PROFILE.resistance_ohm
