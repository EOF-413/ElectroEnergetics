"""Electrical behavior for the AC/DC board connector."""

from .base import ComponentProfile

PROFILE = ComponentProfile(
    "Вход 220 В AC / 50 Гц; выход 12 В DC, до 2 А / 24 Вт; КПД 85%.",
    resistance_ohm=0.2,
)


def resistance_ohm(_item):
    return PROFILE.resistance_ohm
