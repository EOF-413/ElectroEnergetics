"""Board state and component placement rules."""

import math
from dataclasses import dataclass, field

GRID_WIDTH = 16
GRID_HEIGHT = 16
FRONT_LAYER = 0
BACK_LAYER = 1
VALID_LAYERS = (FRONT_LAYER, BACK_LAYER)
MIN_RESISTANCE_OHM = 1.0
MAX_RESISTANCE_OHM = 1_000_000.0


@dataclass
class PlacedComponent:
    """A component placed on one board layer."""

    component_id: str
    x: int
    y: int
    rotation: int = 0
    value: str = ""
    layer: int = FRONT_LAYER
    resistance_ohm: float | None = None
    switch_on: bool = False
    supply_output_voltage_v: float = 12.0
    failed: bool = False

    @property
    def is_rotated(self):
        return self.rotation % 180 != 0


@dataclass(frozen=True)
class Trace:
    """One orthogonal copper path on the board."""

    layer: int
    points: tuple[tuple[int, int], ...]


@dataclass
class Board:
    """Editable two-layer board with non-overlapping component footprints."""

    width: int = GRID_WIDTH
    height: int = GRID_HEIGHT
    active_layer: int = FRONT_LAYER
    components: list[PlacedComponent] = field(default_factory=list)
    traces: list[Trace] = field(default_factory=list)

    def __post_init__(self):
        if (
            isinstance(self.width, bool)
            or isinstance(self.height, bool)
            or not isinstance(self.width, int)
            or not isinstance(self.height, int)
            or self.width < 1
            or self.height < 1
        ):
            raise ValueError("Размеры платы должны быть положительными.")
        if (
            isinstance(self.active_layer, bool)
            or not isinstance(self.active_layer, int)
            or self.active_layer not in VALID_LAYERS
        ):
            raise ValueError("Неизвестный слой платы.")

    def can_place(
        self,
        item,
        catalog,
        *,
        ignore=None,
    ):
        """Return whether a component footprint fits without a collision."""
        spec = catalog.get(item.component_id)
        if (
            spec is None
            or isinstance(item.layer, bool)
            or not isinstance(item.layer, int)
            or item.layer not in VALID_LAYERS
        ):
            return False
        if (
            not isinstance(item.switch_on, bool)
            or not isinstance(item.failed, bool)
            or isinstance(item.supply_output_voltage_v, bool)
            or not isinstance(item.supply_output_voltage_v, (int, float))
            or not math.isfinite(item.supply_output_voltage_v)
            or not 1 <= item.supply_output_voltage_v <= 24
        ):
            return False
        resistance = item.resistance_ohm
        if item.component_id == "resistor":
            if resistance is not None and (
                isinstance(resistance, bool)
                or not isinstance(resistance, (int, float))
                or not math.isfinite(resistance)
                or not MIN_RESISTANCE_OHM <= resistance <= MAX_RESISTANCE_OHM
            ):
                return False
        elif resistance is not None:
            return False
        if item.component_id == "connector" and any(
            other is not ignore and other.component_id == "connector" for other in self.components
        ):
            return False
        if (
            isinstance(item.rotation, bool)
            or not isinstance(item.rotation, int)
            or item.rotation not in (0, 90, 180, 270)
            or isinstance(item.x, bool)
            or isinstance(item.y, bool)
            or not isinstance(item.x, int)
            or not isinstance(item.y, int)
            or item.x < 0
            or item.y < 0
        ):
            return False

        width, height = self.footprint(item, spec)
        if item.x + width > self.width or item.y + height > self.height:
            return False
        for trace in self.traces:
            if trace.layer != item.layer:
                continue
            if any(item.x <= x < item.x + width and item.y <= y < item.y + height for x, y in trace.points):
                return False

        for other in self.components:
            if other is ignore or other.layer != item.layer:
                continue
            other_spec = catalog.get(other.component_id)
            if other_spec is None:
                continue
            other_width, other_height = self.footprint(other, other_spec)
            overlaps = (
                item.x < other.x + other_width
                and item.x + width > other.x
                and item.y < other.y + other_height
                and item.y + height > other.y
            )
            if overlaps:
                return False

        return True

    @staticmethod
    def footprint(item, spec):
        """Return a component's grid footprint after rotation."""
        if item.is_rotated:
            return spec.height, spec.width
        return spec.width, spec.height

    @staticmethod
    def pad_position(
        item,
        pad,
        spec,
    ):
        """Return a source pad's grid position after component rotation."""
        if item.rotation % 360 == 90:
            local_x = spec.height - 1 - pad.y
            local_y = pad.x
        elif item.rotation % 360 == 180:
            local_x = spec.width - 1 - pad.x
            local_y = spec.height - 1 - pad.y
        elif item.rotation % 360 == 270:
            local_x = pad.y
            local_y = spec.width - 1 - pad.x
        else:
            local_x, local_y = pad.x, pad.y
        return item.x + local_x, item.y + local_y

    def add_component(self, item, catalog):
        """Add a component when its position is valid."""
        if not self.can_place(item, catalog):
            return False
        self.components.append(item)
        return True

    def pad_at(
        self,
        x,
        y,
        catalog,
        layer=None,
    ):
        """Return whether a contact pad occupies the requested grid cell."""
        if isinstance(x, bool) or isinstance(y, bool) or not isinstance(x, int) or not isinstance(y, int):
            return False
        selected_layer = self.active_layer if layer is None else layer
        if (
            isinstance(selected_layer, bool)
            or not isinstance(selected_layer, int)
            or selected_layer not in VALID_LAYERS
        ):
            return False
        for item in self.components:
            spec = catalog.get(item.component_id)
            if spec is None:
                continue
            if any(self.pad_position(item, pad, spec) == (x, y) for pad in spec.pads):
                return True
        return False

    def can_trace_point(
        self,
        x,
        y,
        catalog,
        layer=None,
    ):
        """Return whether a copper path can occupy a grid point."""
        selected_layer = self.active_layer if layer is None else layer
        if (
            isinstance(selected_layer, bool)
            or not isinstance(selected_layer, int)
            or selected_layer not in VALID_LAYERS
            or isinstance(x, bool)
            or isinstance(y, bool)
            or not isinstance(x, int)
            or not isinstance(y, int)
            or not 0 <= x < self.width
            or not 0 <= y < self.height
        ):
            return False
        component = self.component_at(x, y, catalog, selected_layer)
        if component is None:
            return True
        spec = catalog.get(component.component_id)
        return spec is not None and any(self.pad_position(component, pad, spec) == (x, y) for pad in spec.pads)

    def add_trace(self, trace, catalog):
        """Add a validated copper path that may start or end anywhere."""
        if (
            isinstance(trace.layer, bool)
            or not isinstance(trace.layer, int)
            or trace.layer not in VALID_LAYERS
            or not trace.points
            or any(not _is_grid_point(point) for point in trace.points)
            or len(set(trace.points)) != len(trace.points)
        ):
            return False
        for point in trace.points:
            if not self.can_trace_point(*point, catalog, trace.layer):
                return False
        for start, end in zip(trace.points, trace.points[1:]):
            if abs(start[0] - end[0]) + abs(start[1] - end[1]) != 1:
                return False
        self.traces.append(trace)
        return True

    def trace_at(self, x, y, layer=None):
        """Find a trace passing through a grid cell."""
        selected_layer = self.active_layer if layer is None else layer
        for trace in reversed(self.traces):
            if trace.layer == selected_layer and (x, y) in trace.points:
                return trace
        return None

    def remove_trace(self, trace):
        """Remove a trace from the board."""
        try:
            self.traces.remove(trace)
        except ValueError:
            return False
        return True

    def component_at(
        self,
        x,
        y,
        catalog,
        layer=None,
    ):
        """Find the topmost component covering a grid cell."""
        selected_layer = self.active_layer if layer is None else layer
        for item in reversed(self.components):
            if item.layer != selected_layer:
                continue
            spec = catalog.get(item.component_id)
            if spec is None:
                continue
            width, height = self.footprint(item, spec)
            if item.x <= x < item.x + width and item.y <= y < item.y + height:
                return item
        return None

    def remove_component(
        self,
        item,
        catalog,
    ):
        """Remove a component and any traces connected to its pads."""
        spec = catalog.get(item.component_id)
        try:
            self.components.remove(item)
        except ValueError:
            return False
        if spec is not None:
            pad_cells = {self.pad_position(item, pad, spec) for pad in spec.pads}
            self.traces = [trace for trace in self.traces if not any(point in pad_cells for point in trace.points)]
        return True


def _is_grid_point(value):
    return (
        isinstance(value, tuple)
        and len(value) == 2
        and all(isinstance(coordinate, int) and not isinstance(coordinate, bool) for coordinate in value)
    )
