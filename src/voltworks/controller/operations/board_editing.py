"""BoardEditing operations."""

from voltworks.model.board import (
    BACK_LAYER,
    FRONT_LAYER,
    Board,
    PlacedComponent,
)


class _BoardEditingOperations:
    def position_measurement_probe(self, x, y):
        """Place the selected measurement tool on a copper trace point."""
        if self.measurement_tool_selected is None:
            self.status_message = "Сначала выберите измерительный прибор."
            return False
        if self.measurement_tool_selected == self.MULTIMETER_TOOL_ID:
            self.status_message = "Перетащите щуп мультиметра к точке измерения."
            return False
        board = self.project.board
        if board.trace_at(x, y, board.active_layer) is None:
            self.measurement_position = None
            self.status_message = "Прибор можно вести только вдоль дорожки."
            return False
        self.measurement_position = (x, y)
        self.status_message = "Прибор на дорожке. Электрические показания появятся после подключения модели симуляции."
        return True

    def clear_measurement_position(self):
        """Remove the temporary instrument marker from the board."""
        self.measurement_position = None

    def place(self, x, y):
        """Place the selected component on the active board layer."""
        if self.selected_component_id is None:
            self.status_message = "Сначала выберите деталь в каталоге."
            return False

        template = self._placement_template
        item = PlacedComponent(
            component_id=self.selected_component_id,
            x=x,
            y=y,
            rotation=self.rotation,
            value=template.value if template is not None else "",
            layer=self.project.board.active_layer,
            resistance_ohm=(
                template.resistance_ohm
                if template is not None
                else 1_000.0
                if self.selected_component_id == "resistor"
                else None
            ),
            switch_on=template.switch_on if template is not None else False,
            supply_output_voltage_v=(template.supply_output_voltage_v if template is not None else 12.0),
        )
        if not self.project.board.add_component(item, self.catalog):
            self.status_message = "Здесь недостаточно места или участок уже занят."
            return False

        self.selected_item = None
        self.selected_component_id = None
        self._placement_template = None
        self.trace_tool_selected = False
        self.measurement_tool_selected = None
        self.measurement_position = None
        self.pending_trace_points = None
        self.is_dirty = True
        self.status_message = f"{self.catalog[item.component_id].name} установлен. Выберите следующую деталь."
        self._run_simulation()
        return True

    def delete_selected(self):
        """Remove the selected placed component."""
        if self.selected_item is None:
            self.status_message = "Сначала выберите деталь на плате."
            return False
        if self.selected_item.failed:
            self.status_message = "Сгоревшую деталь нельзя удалить до замены."
            return False
        name = self.catalog[self.selected_item.component_id].name
        removed = self.project.board.remove_component(
            self.selected_item,
            self.catalog,
        )
        if removed:
            if self.selected_item.component_id == "connector":
                self._clear_multimeter_mains_probes(self.project.power_strip.socket_index)
                self.project.power_strip.socket_index = None
            self.selected_item = None
            self._clear_measurement_if_unwired()
            self.is_dirty = True
            self.status_message = f"{name} удалён с платы."
            self._run_simulation()
        return removed

    def delete_at(self, x, y):
        """Delete the component or trace under a right-clicked grid cell."""
        board = self.project.board
        item = board.component_at(x, y, self.catalog)
        if item is not None:
            if item.failed:
                self.status_message = "Сгоревшую деталь нельзя удалить до замены."
                return False
            name = self.catalog[item.component_id].name
            if item.component_id == "connector":
                self._clear_multimeter_mains_probes(self.project.power_strip.socket_index)
                self.project.power_strip.socket_index = None
            board.remove_component(item, self.catalog)
            if item is self.selected_item:
                self.selected_item = None
                self.selected_component_id = None
                self._placement_template = None
            self._clear_measurement_if_unwired()
            self.is_dirty = True
            self.status_message = f"{name} удалён с платы."
            self._run_simulation()
            return True

        trace = board.trace_at(x, y)
        if trace is None:
            self.status_message = "В этой клетке нечего удалять."
            return False
        board.remove_trace(trace)
        self._clear_measurement_if_unwired()
        self.is_dirty = True
        self.status_message = "Дорожка удалена."
        self._run_simulation()
        return True

    def rotate_selected(self):
        """Rotate the selected placed component or placement preview."""
        if self.trace_tool_selected:
            self.status_message = "Дорожку нельзя поворачивать."
            return False
        if self.measurement_tool_selected is not None:
            self.status_message = "Измерительный прибор нельзя поворачивать."
            return False
        if self.selected_item is None:
            return self.rotate_placement_preview()

        current = self.selected_item
        spec = self.catalog[current.component_id]
        if current.failed:
            self.status_message = "Сгоревшую деталь нельзя повернуть до замены."
            return False
        pad_cells = {Board.pad_position(current, pad, spec) for pad in spec.pads}
        if any(any(point in pad_cells for point in trace.points) for trace in self.project.board.traces):
            self.status_message = "Сначала удалите дорожки, подключённые к этой детали."
            return False
        rotated = PlacedComponent(
            component_id=current.component_id,
            x=current.x,
            y=current.y,
            rotation=(current.rotation + 90) % 360,
            value=current.value,
            layer=current.layer,
            resistance_ohm=current.resistance_ohm,
            switch_on=current.switch_on,
            supply_output_voltage_v=current.supply_output_voltage_v,
            failed=current.failed,
        )
        board = self.project.board
        if not board.can_place(rotated, self.catalog, ignore=current):
            self.status_message = "Поворот невозможен: место занято или деталь выходит за край платы."
            return False

        index = board.components.index(current)
        board.components[index] = rotated
        self.selected_item = rotated
        self.rotation = rotated.rotation
        self.is_dirty = True
        self.status_message = f"Поворот детали: {rotated.rotation}°."
        self._run_simulation()
        return True

    def rotate_placement_preview(self):
        """Rotate only the catalog-selected placement preview."""
        if self.selected_component_id is None or self.selected_item is not None:
            self.status_message = "Сначала выберите деталь для размещения."
            return False
        self.rotation = (self.rotation + 90) % 360
        self.status_message = f"Поворот предпросмотра: {self.rotation}°."
        return True

    def cancel_placement(self):
        """Cancel the item or tool currently held without changing the board."""
        if self.selected_item is not None or not (
            self.selected_component_id is not None
            or self.trace_tool_selected
            or self.measurement_tool_selected is not None
            or self.pending_trace_points is not None
        ):
            return False
        self.selected_component_id = None
        self._placement_template = None
        self.trace_tool_selected = False
        self.measurement_tool_selected = None
        self.pending_trace_points = None
        self.rotation = 0
        self.status_message = "Предмет в руке сброшен."
        return True

    def switch_layer(self):
        """Switch between the front and back board layers."""
        board = self.project.board
        board.active_layer = BACK_LAYER if board.active_layer == FRONT_LAYER else FRONT_LAYER
        self.selected_item = None
        self.measurement_position = None
        self.pending_trace_points = None
        self.is_dirty = True
        layer_name = "обратный" if board.active_layer == BACK_LAYER else "лицевой"
        self.status_message = f"Активен {layer_name} слой. Контакты видны с обеих сторон."
        return board.active_layer
