"""Input and board interaction handlers for EditorView."""

from __future__ import annotations

import arcade

from voltworks.model.board import PlacedComponent
from voltworks.view.hit_testing import point_in_bounds
from voltworks.view.placement import centered_placement_origin


class _ModernEditorInteraction:
    def on_mouse_press(self, x, y, button, _modifiers):
        x, y = self._to_logical_coordinates(x, y)
        self._update_catalog_hover(x, y)
        if button == arcade.MOUSE_BUTTON_RIGHT:
            if self._remove_multimeter_probe_at(x, y):
                return
            if self._remove_current_clamp_at(x, y):
                return
            if self.controller.cancel_placement():
                self._trace_dragging = False
                self._trace_cursor = None
                self._current_clamp_dragging = False
                self._current_clamp_cursor = None
                self._multimeter_probe_dragging = None
                self._multimeter_drag_cursor = None
                return
            socket_index = self.controller.project.power_strip.socket_index
            socket_bounds = self._buttons.get(f"power-socket-{socket_index}") if socket_index is not None else None
            if socket_bounds is not None and point_in_bounds(
                socket_bounds,
                x,
                y,
            ):
                self.controller.unplug_power_supply()
                return
            cell = self._screen_to_cell(x, y)
            if cell is not None:
                self.controller.delete_at(*cell)
            return
        if button == arcade.MOUSE_BUTTON_MIDDLE:
            cell = self._screen_to_cell(x, y)
            self._move_offset = None
            self._move_origin = None
            self._move_target = None
            self._move_dragged = False
            if cell is not None:
                if self.controller.select_item_at(*cell):
                    item = self.controller.selected_item
                    if item is not None:
                        self._move_offset = (cell[0] - item.x, cell[1] - item.y)
                        self._move_origin = (item.x, item.y)
                elif self.controller.selected_component_id is not None:
                    self.controller.rotate_placement_preview()
            return
        if button != arcade.MOUSE_BUTTON_LEFT:
            return

        for name, bounds in self._buttons.items():
            if point_in_bounds(bounds, x, y):
                self._activate_button(name)
                return

        for category, bounds in self._category_buttons.items():
            if point_in_bounds(bounds, x, y):
                self._selected_category = category
                self._component_scroll = 0
                return
        for component_id, bounds in self._component_rows.items():
            if point_in_bounds(bounds, x, y):
                if component_id == self.controller.TRACE_TOOL_ID:
                    self.controller.select_trace_tool()
                elif component_id in self.controller.MEASUREMENT_TOOL_IDS:
                    self.controller.select_measurement_tool(component_id)
                else:
                    self.controller.select_component(component_id)
                return
        if self._pick_up_desk_object(x, y) or self._pick_up_board_clamp(x, y):
            return
        if self._handle_multimeter_press(x, y):
            return

        cell = self._screen_to_cell(x, y)
        if cell is not None and self.controller.select_board_item_from_placement(*cell):
            return
        if cell is not None:
            if self.controller.measurement_tool_selected is not None:
                if self.controller.measurement_tool_selected == self.controller.MULTIMETER_TOOL_ID:
                    return
                self._current_clamp_dragging = True
                self._current_clamp_cursor = (x, y)
            elif self.controller.trace_tool_selected:
                self._trace_dragging = self.controller.start_trace(*cell)
                self._trace_cursor = (x, y) if self._trace_dragging else None
            elif self.controller.project.board.pad_at(
                *cell,
                self.controller.catalog,
            ):
                self._trace_dragging = self.controller.start_trace(*cell)
                self._trace_cursor = (x, y) if self._trace_dragging else None
            else:
                component = self.controller.project.board.component_at(
                    *cell,
                    self.controller.catalog,
                )
                if component is not None:
                    self.controller.select_item_at(*cell)
                    if component.component_id == "switch":
                        self.controller.toggle_selected_switch()
                elif self.controller.selected_item is not None:
                    self.controller.clear_selection()
                else:
                    self.controller.place(*self._placement_origin_at(x, y))
            return
        self.controller.clear_selection()

    def on_mouse_drag(
        self,
        x,
        y,
        _delta_x,
        _delta_y,
        buttons,
        _modifiers,
    ):
        x, y = self._to_logical_coordinates(x, y)
        self._update_catalog_hover(x, y)
        self._hover_cell = self._placement_origin_at(x, y)
        if self._current_clamp_dragging and buttons & arcade.MOUSE_BUTTON_LEFT:
            self._current_clamp_cursor = (x, y)
            return
        if self._multimeter_probe_dragging and buttons & arcade.MOUSE_BUTTON_LEFT:
            self._multimeter_drag_cursor = (x, y)
            return
        if self._trace_dragging and buttons & arcade.MOUSE_BUTTON_LEFT:
            self._trace_cursor = (x, y)
            if self._hover_cell is not None:
                self.controller.extend_trace_to(*self._hover_cell)
            return
        if self._move_offset is not None and buttons & arcade.MOUSE_BUTTON_MIDDLE:
            self._move_dragged = True
            if self._hover_cell is not None:
                self._move_target = (
                    self._hover_cell[0] - self._move_offset[0],
                    self._hover_cell[1] - self._move_offset[1],
                )

    def on_mouse_release(
        self,
        x,
        y,
        button,
        _modifiers,
    ):
        x, y = self._to_logical_coordinates(x, y)
        cell = self._screen_to_cell(x, y)
        if button == arcade.MOUSE_BUTTON_LEFT and self._current_clamp_dragging:
            self._drop_current_clamp(x, y)
            return
        if button == arcade.MOUSE_BUTTON_LEFT and self._multimeter_probe_dragging:
            self._drop_multimeter_probe(x, y)
            return
        if button == arcade.MOUSE_BUTTON_LEFT and self._trace_dragging:
            self._trace_dragging = False
            self._trace_cursor = None
            if cell is None:
                self.controller.finish_trace()
            else:
                self.controller.finish_trace(*cell)
        elif button == arcade.MOUSE_BUTTON_MIDDLE and self._move_offset is not None:
            target = self._move_target if cell is not None else None
            origin = self._move_origin
            dragged = self._move_dragged
            self._move_offset = None
            self._move_origin = None
            self._move_target = None
            self._move_dragged = False
            if dragged:
                if target is not None and target != origin:
                    self.controller.move_selected_to(*target)
            else:
                self.controller.copy_selected_for_placement()

    def on_mouse_motion(self, x, y, _delta_x, _delta_y):
        x, y = self._to_logical_coordinates(x, y)
        self._update_catalog_hover(x, y)
        self._hover_cell = self._placement_origin_at(x, y)

    def on_update(self, delta_time):
        self._flow_time += delta_time
        self.controller.update(delta_time)
        self._advance_multimeter_animation(delta_time)
        self._quick_access_handler.update()

    def on_mouse_scroll(
        self,
        x,
        y,
        _scroll_x,
        scroll_y,
    ):
        x, y = self._to_logical_coordinates(x, y)
        if self._handle_multimeter_scroll(x, y, scroll_y):
            return
        if not point_in_bounds(self._left_panel, x, y):
            return
        component_count = len(self._catalog_sections[self._selected_category])
        row_height = min(
            36.0,
            max(22.0, (self._left_panel[3] - 242) / 18),
        )
        visible_count = max(1, int((self._left_panel[3] - 220) // row_height))
        maximum_scroll = max(0, component_count - visible_count)
        self._component_scroll = max(
            0,
            min(maximum_scroll, self._component_scroll - int(scroll_y)),
        )

    def on_key_press(self, symbol, modifiers):
        if modifiers & arcade.key.MOD_CTRL:
            if symbol == arcade.key.S:
                self._invoke(self.on_save_requested)
            elif symbol == arcade.key.O:
                self._invoke(self.on_open_requested)
            elif symbol == arcade.key.N:
                self.on_new_requested()
            return

        if self._quick_access_handler.on_key_press(
            symbol,
            self._hovered_catalog_id,
            self.controller.quick_access_target_id,
        ):
            return

        if symbol == arcade.key.TAB:
            self.controller.switch_layer()
        elif symbol == arcade.key.R:
            self.controller.rotate_selected()
        elif symbol in (arcade.key.DELETE, arcade.key.BACKSPACE):
            self.controller.delete_selected()
        elif symbol == arcade.key.ESCAPE:
            self.controller.clear_selection()

    def on_key_release(self, symbol, _modifiers):
        self._quick_access_handler.on_key_release(symbol)

    def _activate_button(self, name):
        if name == "save":
            self._invoke(self.on_save_requested)
        elif name == "open":
            self._invoke(self.on_open_requested)
        elif name == "new":
            self.on_new_requested()
        elif name == "delete":
            self.controller.delete_selected()
        elif name == "rotate":
            self.controller.rotate_selected()
        elif name == "power-strip-switch":
            self.controller.toggle_power_strip()
        elif name.startswith("power-socket-"):
            self.controller.plug_into_socket(int(name.rsplit("-", 1)[1]))
        elif name == "supply-voltage-down":
            self.controller.adjust_supply_output_voltage(-1.0)
        elif name == "supply-voltage-up":
            self.controller.adjust_supply_output_voltage(1.0)
        elif name == "resistance-down":
            self.controller.adjust_selected_resistance(-100.0)
        elif name == "resistance-up":
            self.controller.adjust_selected_resistance(100.0)
        elif name == "replace-component":
            self.controller.replace_selected_component()

    def _invoke(self, callback):
        try:
            callback()
        except (OSError, ValueError) as error:
            self.controller.report_error(error)

    def _screen_to_cell(self, x, y):
        origin_x, origin_y = self._grid_origin
        grid_width, grid_height = self._grid_rect[2:]
        if not (origin_x <= x < origin_x + grid_width and origin_y <= y < origin_y + grid_height):
            return None
        return (
            int((x - origin_x) // self._cell_size),
            int((y - origin_y) // self._cell_size),
        )

    def _placement_origin_at(self, x, y):
        cell = self._screen_to_cell(x, y)
        component_id = self.controller.selected_component_id
        if cell is None or component_id is None or self.controller.selected_item is not None:
            return cell
        spec = self.controller.catalog[component_id]
        preview = PlacedComponent(
            component_id=component_id,
            x=0,
            y=0,
            rotation=self.controller.rotation,
        )
        footprint = self.controller.project.board.footprint(preview, spec)
        return centered_placement_origin(
            x,
            y,
            self._grid_origin,
            self._cell_size,
            footprint,
        )
