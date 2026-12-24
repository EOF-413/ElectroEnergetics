"""Electrical behavior for the board lamp."""

from .base import ComponentProfile

PROFILE = ComponentProfile(
    "96 Ом при 12 В; предел 2 Вт.",
    resistance_ohm=96.0,
    rated_power_w=2.0,
)


def resistance_ohm(_item):
    return PROFILE.resistance_ohm
