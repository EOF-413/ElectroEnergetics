"""Component selection, duplication, and movement operations."""

from voltworks.model.board import (
    PlacedComponent,
)


class _ComponentMovementOperations:
    def select_board_item_from_placement(self, x, y):
        """Prefer an installed component over a pending placement at the same cell."""
        if self.selected_component_id is None:
            return False
        item = self.project.board.component_at(x, y, self.catalog)
        if item is None:
            return False
        self.cancel_placement()
        self.select_item_at(x, y)
        if item.component_id == "switch" and self.selected_item is item:
            self.toggle_selected_switch()
        return True

    def select_item_at(self, x, y):
        """Select a component occupying a cell on the active layer."""
        item = self.project.board.component_at(x, y, self.catalog)
        if item is None:
            self.selected_item = None
            return False
        self.selected_item = item
        self.selected_component_id = None
        self._placement_template = None
        self.trace_tool_selected = False
        self.measurement_tool_selected = None
        self.measurement_position = None
        self.pending_trace_points = None
        if item.failed:
            self.status_message = "Компонент неисправен. Дождитесь окончания анимации и замените его вручную."
        else:
            self.status_message = f"Выбрана деталь: {self.catalog[item.component_id].name}."
        return True

    def copy_selected_for_placement(self):
        """Select a fresh placement of the currently selected component."""
        item = self.selected_item
        if item is None:
            self.status_message = "Сначала выберите деталь на плате."
            return False
        if item.failed:
            self.status_message = "Сгоревшую деталь нельзя переместить до замены."
            return False
        self.selected_component_id = item.component_id
        self._placement_template = PlacedComponent(
            component_id=item.component_id,
            x=item.x,
            y=item.y,
            rotation=item.rotation,
            value=item.value,
            layer=item.layer,
            resistance_ohm=item.resistance_ohm,
            switch_on=item.switch_on,
            supply_output_voltage_v=item.supply_output_voltage_v,
        )
        self.selected_item = None
        self.trace_tool_selected = False
        self.measurement_tool_selected = None
        self.measurement_position = None
        self.pending_trace_points = None
        self.rotation = item.rotation
        self.status_message = (
            f"Выбрана копия: {self.catalog[item.component_id].name}. Наведите на плату и установите ЛКМ."
        )
        return True

    def can_move_selected_to(self, x, y):
        """Check whether the selected component can move to a grid position."""
        current = self.selected_item
        if current is None or current.failed or self._has_connected_trace(current):
            return False
        candidate = PlacedComponent(
            component_id=current.component_id,
            x=x,
            y=y,
            rotation=current.rotation,
            value=current.value,
            layer=current.layer,
            resistance_ohm=current.resistance_ohm,
            switch_on=current.switch_on,
            supply_output_voltage_v=current.supply_output_voltage_v,
            failed=current.failed,
        )
        return self.project.board.can_place(
            candidate,
            self.catalog,
            ignore=current,
        )

    def move_selected_to(self, x, y):
        """Move the selected component after validating its destination."""
        current = self.selected_item
        if current is None:
            self.status_message = "Сначала выберите деталь на плате."
            return False
        if current.failed:
            self.status_message = "Сгоревшую деталь нельзя переместить до замены."
            return False
        if self._has_connected_trace(current):
            self.status_message = "Сначала удалите дорожки, подключённые к этой детали."
            return False
        if (x, y) == (current.x, current.y):
            return True

        candidate = PlacedComponent(
            component_id=current.component_id,
            x=x,
            y=y,
            rotation=current.rotation,
            value=current.value,
            layer=current.layer,
            resistance_ohm=current.resistance_ohm,
            switch_on=current.switch_on,
            supply_output_voltage_v=current.supply_output_voltage_v,
            failed=current.failed,
        )
        board = self.project.board
        if not board.can_place(candidate, self.catalog, ignore=current):
            self.status_message = "Перемещение невозможно: место занято или выходит за край платы."
            return False

        current.x = candidate.x
        current.y = candidate.y
        self.selected_item = current
        self.is_dirty = True
        self.status_message = "Компонент перемещён."
        self._run_simulation()
        return True
