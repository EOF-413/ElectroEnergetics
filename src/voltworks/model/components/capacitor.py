"""Electrical behavior for the board capacitor."""

from .base import OPEN_CIRCUIT_RESISTANCE_OHM, ComponentProfile

PROFILE = ComponentProfile(
    "100 мкФ, 16 В DC; в установившейся DC-модели разомкнут.",
    resistance_ohm=OPEN_CIRCUIT_RESISTANCE_OHM,
)


def resistance_ohm(_item):
    return PROFILE.resistance_ohm
