"""Immutable result records produced by electrical simulation."""

from dataclasses import dataclass

from voltworks.model.board import PlacedComponent
from voltworks.model.electrical_simulation.network import TracePoint


@dataclass(frozen=True)
class ComponentLoad:
    """Calculated operating point for one configured two-terminal load."""

    component: PlacedComponent
    power_w: float
    current_a: float
    heat_loss_w: float
    voltage_v: float


@dataclass(frozen=True)
class SimulationResult:
    """Observable DC supply state and calculated board loads."""

    supply: PlacedComponent | None
    powered: bool
    output_voltage_v: float | None
    current_a: float | None
    load_power_w: float
    input_power_w: float | None
    heat_loss_w: float | None
    lamp_on: bool
    status: str
    loads: tuple[ComponentLoad, ...] = ()
    failed_loads: tuple[PlacedComponent, ...] = ()
    failed_supply: PlacedComponent | None = None
    trace_currents: dict[TracePoint, float] | None = None
    trace_voltages: dict[TracePoint, float] | None = None
    energized_components: tuple[PlacedComponent, ...] = ()

    def current_at(self, layer, x, y):
        """Return calculated current at a board trace point, if it is powered."""
        if self.trace_currents is None:
            return None
        return self.trace_currents.get((layer, x, y))

    def voltage_at(self, layer, x, y):
        """Return the voltage relative to DC− at a powered trace point."""
        if self.trace_voltages is None:
            return None
        return self.trace_voltages.get((layer, x, y))
