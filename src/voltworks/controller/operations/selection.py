"""Selection operations."""


class _SelectionOperations:
    def bind_quick_access(self, slot, item_id):
        """Bind a digit to a catalog item or editor tool."""
        available_items = {
            *self.catalog,
            self.TRACE_TOOL_ID,
            *self.MEASUREMENT_TOOL_IDS,
        }
        if item_id is None:
            self.status_message = "Наведите на элемент или выберите его перед назначением клавиши."
            return False
        if isinstance(slot, bool) or not isinstance(slot, int) or not 0 <= slot <= 9 or item_id not in available_items:
            self.status_message = "Не удалось назначить быстрый доступ."
            return False
        self.quick_access_bindings[slot] = item_id
        self.status_message = f"Элемент привязан к клавише {slot}."
        return True

    @property
    def quick_access_target_id(self):
        """Return the currently selected component or tool for key binding."""
        if self.selected_item is not None:
            return self.selected_item.component_id
        if self.selected_component_id is not None:
            return self.selected_component_id
        if self.trace_tool_selected:
            return self.TRACE_TOOL_ID
        return self.measurement_tool_selected

    def activate_quick_access(self, slot):
        """Select the item or tool bound to a digit."""
        item_id = self.quick_access_bindings.get(slot)
        if item_id is None:
            self.status_message = f"Клавиша {slot} не назначена."
            return False
        if item_id == self.TRACE_TOOL_ID:
            self.select_trace_tool()
        elif item_id in self.MEASUREMENT_TOOL_IDS:
            self.select_measurement_tool(item_id)
        else:
            self.select_component(item_id)
        return True

    def select_component(self, component_id):
        """Select a catalog component for placement."""
        if component_id not in self.catalog:
            self.status_message = "Компонент отсутствует в каталоге."
            return False
        self.selected_component_id = component_id
        self.selected_item = None
        self._placement_template = None
        self.trace_tool_selected = False
        self.measurement_tool_selected = None
        self.measurement_position = None
        self.pending_trace_points = None
        self.status_message = f"Выбрана деталь: {self.catalog[component_id].name}."
        return True

    def select_trace_tool(self):
        """Select the catalog's route tool instead of a board component."""
        self.selected_component_id = None
        self.selected_item = None
        self._placement_template = None
        self.trace_tool_selected = True
        self.measurement_tool_selected = None
        self.measurement_position = None
        self.pending_trace_points = None
        self.status_message = "Зажмите ЛКМ на плате и ведите дорожку."

    def select_measurement_tool(self, tool_id):
        """Select a measurement tool that can be dragged along a trace."""
        if tool_id not in self.MEASUREMENT_TOOL_IDS:
            self.status_message = "Неизвестный измерительный прибор."
            return False
        self.selected_component_id = None
        self.selected_item = None
        self._placement_template = None
        self.trace_tool_selected = False
        self.measurement_tool_selected = tool_id
        self.measurement_position = None
        self.pending_trace_points = None
        self.status_message = (
            "Перетащите два щупа мультиметра; режим задаётся переключателем."
            if tool_id == self.MULTIMETER_TOOL_ID
            else "Зажмите ЛКМ на дорожке и ведите прибор вдоль неё."
        )
        return True

    def clear_selection(self):
        """Clear the selected placed item without changing the active tool."""
        if self.pending_trace_points is not None:
            self.pending_trace_points = None
            self.status_message = "Прокладка дорожки отменена."
        self.selected_item = None

    def report_error(self, error):
        """Expose an operation error in the application status line."""
        self.status_message = f"Ошибка проекта: {error}"
