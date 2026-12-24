"""Electrical behavior for the board switch."""

from .base import OPEN_CIRCUIT_RESISTANCE_OHM, ComponentProfile

PROFILE = ComponentProfile(
    "0,05 Ом во включённом состоянии; разомкнут в выключенном.",
    resistance_ohm=0.05,
    open_resistance_ohm=OPEN_CIRCUIT_RESISTANCE_OHM,
    max_current_a=1.0,
)


def resistance_ohm(item):
    if item.switch_on:
        return PROFILE.resistance_ohm
    return PROFILE.open_resistance_ohm
