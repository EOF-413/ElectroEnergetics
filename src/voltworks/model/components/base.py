"""Shared electrical profile type for board components."""

from dataclasses import dataclass

OPEN_CIRCUIT_RESISTANCE_OHM = 1_000_000_000_000.0


@dataclass(frozen=True)
class ComponentProfile:
    description: str
    resistance_ohm: float
    rated_power_w: float | None = None
    max_current_a: float | None = None
    open_resistance_ohm: float | None = None
