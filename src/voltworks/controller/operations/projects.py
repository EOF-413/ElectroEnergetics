"""Project operations."""

from pathlib import Path

from voltworks.model.board import (
    BACK_LAYER,
    FRONT_LAYER,
    Board,
)
from voltworks.model.electrical import (
    simulate_board,
)
from voltworks.model.project import Project


class _ProjectOperations:
    def new_project(self):
        """Start a fresh project and clear selection and file association."""
        self._clear_multimeter_probes()
        self.project = Project()
        self._component_failure_timers.clear()
        self.selected_item = None
        self.selected_component_id = None
        self._placement_template = None
        self.trace_tool_selected = False
        self.measurement_tool_selected = None
        self.measurement_position = None
        self.pending_trace_points = None
        self.rotation = 0
        self.project_path = None
        self.is_dirty = False
        self.simulation_result = simulate_board(
            self.project.board,
            self.catalog,
            self.project.power_strip,
        )
        self.status_message = "Создан новый проект."

    def save_project(self, path):
        """Save the active project and remember its file path."""
        destination = Path(path)
        self.project.save(destination)
        self.project_path = destination
        self.is_dirty = False
        self.status_message = f"Проект сохранён: {destination.name}."

    def load_project(self, path):
        """Load a project after validating all component placements."""
        loaded_project = Project.load(path)
        loaded_board = loaded_project.board
        validated_board = Board(
            width=loaded_board.width,
            height=loaded_board.height,
            active_layer=loaded_board.active_layer,
        )

        for item in loaded_board.components:
            if item.layer not in (FRONT_LAYER, BACK_LAYER):
                raise ValueError(f"У компонента {item.component_id!r} неизвестный слой.")
            if not validated_board.add_component(item, self.catalog):
                raise ValueError(f"Невозможно разместить компонент {item.component_id!r} из файла.")
        for trace in loaded_board.traces:
            if not validated_board.add_trace(trace, self.catalog):
                raise ValueError("Невозможно проложить дорожку из файла.")

        loaded_project.board = validated_board
        self._clear_multimeter_probes()
        self.project = loaded_project
        self._component_failure_timers = {
            id(item): self.BREAK_DURATION_SECONDS for item in validated_board.components if item.failed
        }
        self.selected_item = None
        self.selected_component_id = None
        self._placement_template = None
        self.trace_tool_selected = False
        self.measurement_tool_selected = None
        self.measurement_position = None
        self.pending_trace_points = None
        self.rotation = 0
        self.project_path = Path(path)
        self.is_dirty = False
        self._run_simulation()
        self.status_message = f"Проект открыт: {self.project_path.name}."
