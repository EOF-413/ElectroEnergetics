"""Component-specific electrical profiles and behavior."""

from .base import OPEN_CIRCUIT_RESISTANCE_OHM, ComponentProfile
from .registry import COMPONENT_PROFILES, COMPONENTS, component_resistance_ohm

__all__ = (
    "COMPONENTS",
    "COMPONENT_PROFILES",
    "ComponentProfile",
    "OPEN_CIRCUIT_RESISTANCE_OHM",
    "component_resistance_ohm",
)
