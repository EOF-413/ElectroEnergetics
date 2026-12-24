"""Electrical behavior for the adjustable board resistor."""

from .base import ComponentProfile

PROFILE = ComponentProfile(
    "Сопротивление настраивается; предельная мощность 0,25 Вт.",
    resistance_ohm=1_000.0,
    rated_power_w=0.25,
)


def resistance_ohm(item):
    return item.resistance_ohm or PROFILE.resistance_ohm
