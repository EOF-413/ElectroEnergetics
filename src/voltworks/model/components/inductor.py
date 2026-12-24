"""Electrical behavior for the board inductor."""

from .base import ComponentProfile

PROFILE = ComponentProfile(
    "10 мГн, сопротивление обмотки 10 Ом; предел 1 А.",
    resistance_ohm=10.0,
    max_current_a=1.0,
)


def resistance_ohm(_item):
    return PROFILE.resistance_ohm
