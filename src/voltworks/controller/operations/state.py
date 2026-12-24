"""Shared state and initialization for editor-controller operations."""

from pathlib import Path

from voltworks.model.board import (
    PlacedComponent,
)
from voltworks.model.electrical import (
    simulate_board,
)
from voltworks.model.instruments import (
    Multimeter,
)


class _ControllerState:
    TRACE_TOOL_ID = "__trace_tool__"
    MULTIMETER_TOOL_ID = "__multimeter_tool__"
    CURRENT_CLAMP_TOOL_ID = "__current_clamp_tool__"
    BREAK_DURATION_SECONDS = 5.0
    MEASUREMENT_TOOL_IDS = (
        MULTIMETER_TOOL_ID,
        CURRENT_CLAMP_TOOL_ID,
    )

    def __init__(
        self,
        project,
        catalog,
    ):
        self.project = project
        self.catalog = catalog
        self.selected_component_id: str | None = None
        quick_access_items = [
            *catalog,
            self.TRACE_TOOL_ID,
            *self.MEASUREMENT_TOOL_IDS,
        ]
        self.quick_access_bindings = {
            (index + 1) % 10: item_id for index, item_id in enumerate(quick_access_items[:10])
        }
        self._placement_template: PlacedComponent | None = None
        self.selected_item: PlacedComponent | None = None
        self.trace_tool_selected = False
        self.measurement_tool_selected: str | None = None
        self.measurement_position: tuple[int, int] | None = None
        self.multimeter = Multimeter()
        self._multimeter_failure_remaining = 0.0
        self._component_failure_timers = {
            id(item): self.BREAK_DURATION_SECONDS for item in self.project.board.components if item.failed
        }
        self.pending_trace_points: tuple[tuple[int, int], ...] | None = None
        self.rotation = 0
        self.project_path: Path | None = None
        self.is_dirty = False
        self.simulation_result = simulate_board(
            self.project.board,
            self.catalog,
            self.project.power_strip,
        )
        self.status_message = "Выберите деталь или «Дорожку». ПКМ удаляет объект."
