"""Stable public API for the electrical model."""

from voltworks.model.components import (
    COMPONENT_PROFILES,
    OPEN_CIRCUIT_RESISTANCE_OHM,
    ComponentProfile,
    component_resistance_ohm,
)
from voltworks.model.electrical_simulation.network import ElectricalNode, TracePoint
from voltworks.model.electrical_simulation.results import ComponentLoad, SimulationResult
from voltworks.model.electrical_simulation.simulation import simulate_board
from voltworks.model.electrical_simulation.sources import (
    MAX_INPUT_VOLTAGE_RMS,
    MAX_OUTPUT_POWER_W,
    MAX_OUTPUT_VOLTAGE,
    MIN_OUTPUT_VOLTAGE,
    SUPPLY_EFFICIENCY,
    ACSource,
    PowerStrip,
)
from voltworks.model.electrical_simulation.topology import are_board_points_connected, current_path_between_probes

__all__ = (
    "ACSource",
    "COMPONENT_PROFILES",
    "ComponentLoad",
    "ComponentProfile",
    "ElectricalNode",
    "MAX_INPUT_VOLTAGE_RMS",
    "MAX_OUTPUT_POWER_W",
    "MAX_OUTPUT_VOLTAGE",
    "MIN_OUTPUT_VOLTAGE",
    "OPEN_CIRCUIT_RESISTANCE_OHM",
    "PowerStrip",
    "SUPPLY_EFFICIENCY",
    "SimulationResult",
    "TracePoint",
    "are_board_points_connected",
    "component_resistance_ohm",
    "current_path_between_probes",
    "format_resistance_ohm",
    "simulate_board",
)


def format_resistance_ohm(resistance):
    if resistance is None or resistance >= OPEN_CIRCUIT_RESISTANCE_OHM:
        return "разомкнут"
    if resistance >= 1_000_000:
        return f"{resistance / 1_000_000:g} МОм"
    if resistance >= 1_000:
        return f"{resistance / 1_000:g} кОм"
    return f"{resistance:g} Ом"
