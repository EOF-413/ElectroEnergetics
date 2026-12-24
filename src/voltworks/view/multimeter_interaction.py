"""Workbench tool input and placement behavior."""

from __future__ import annotations

from voltworks.view.multimeter_widget import (
    Bounds,
    calculate_multimeter_layout,
    mode_at_point,
    point_on_dial,
    point_on_meter,
    probe_handle_at,
    probe_lead_at,
    probe_location_at,
    probe_tip_position,
    selector_angle_for_mode,
)


class _MultimeterInteraction:
    def _desk_object_bounds(self):
        scale = self._ui_scale
        panel_x, panel_y, panel_width, panel_height = self._board_panel
        grid_right = self._grid_rect[0] + self._grid_rect[2]
        area_x = grid_right + 12 * scale
        area_width = panel_x + panel_width - area_x - 12 * scale
        if area_width < 120 * scale:
            area_width = 128 * scale
            area_x = panel_x + panel_width - area_width - 8 * scale
        center_y = panel_y + panel_height - 82 * scale
        return {
            "trace": (
                area_x + area_width * 0.66 - 31 * scale,
                center_y - 32 * scale,
                62 * scale,
                64 * scale,
            ),
            "current_clamp": (
                area_x + area_width * 0.24 - 30 * scale,
                center_y - 32 * scale,
                60 * scale,
                64 * scale,
            ),
        }

    def _multimeter_layout(self):
        scale = self._ui_scale
        panel_x, panel_y, panel_width, panel_height = self._board_panel
        grid_right = self._grid_rect[0] + self._grid_rect[2]
        meter_x = grid_right + 12 * scale
        meter_width = panel_x + panel_width - meter_x - 12 * scale
        if meter_width < 120 * scale:
            meter_width = 128 * scale
            meter_x = panel_x + panel_width - meter_width - 8 * scale
        meter_area: Bounds = (
            meter_x,
            panel_y + 110 * scale,
            meter_width,
            max(250 * scale, panel_height - 190 * scale),
        )
        return calculate_multimeter_layout(meter_area, scale)

    def _multimeter_socket_bounds(self):
        return {name: bounds for name, bounds in self._buttons.items() if name.startswith("power-socket-")}

    def _multimeter_probe_tips(
        self,
        layout,
    ):
        sockets = self._multimeter_socket_bounds()
        meter = self.controller.multimeter
        red_tip = probe_tip_position(
            meter.red_probe,
            home=layout.red_home,
            grid_origin=self._grid_origin,
            cell_size=self._cell_size,
            socket_bounds=sockets,
        )
        black_tip = probe_tip_position(
            meter.black_probe,
            home=layout.black_home,
            grid_origin=self._grid_origin,
            cell_size=self._cell_size,
            socket_bounds=sockets,
        )
        return red_tip, black_tip

    def _desk_tool_target_at(self, x, y):
        object_bounds = self._desk_object_bounds()
        if any(
            x >= bounds[0] and x <= bounds[0] + bounds[2] and y >= bounds[1] and y <= bounds[1] + bounds[3]
            for bounds in object_bounds.values()
        ):
            if self._inside(object_bounds["trace"], x, y):
                return self.controller.TRACE_TOOL_ID
            return self.controller.CURRENT_CLAMP_TOOL_ID
        if self._clamp_on_board_at(x, y):
            return self.controller.CURRENT_CLAMP_TOOL_ID
        layout = self._multimeter_layout()
        red_tip, black_tip = self._multimeter_probe_tips(layout)
        if point_on_meter(layout, x, y) or probe_handle_at(
            x,
            y,
            red_tip,
            black_tip,
        ):
            return self.controller.MULTIMETER_TOOL_ID
        return None

    def _handle_multimeter_press(self, x, y):
        layout = self._multimeter_layout()
        red_tip, black_tip = self._multimeter_probe_tips(layout)
        if self.controller.multimeter.failed:
            if point_on_meter(layout, x, y) or probe_handle_at(
                x,
                y,
                red_tip,
                black_tip,
            ):
                self.controller.status_message = "Мультиметр сгорел. Дождитесь замены."
                return True
            return False
        color = probe_handle_at(x, y, red_tip, black_tip)
        if color is not None:
            self.controller.select_measurement_tool(self.controller.MULTIMETER_TOOL_ID)
            self._multimeter_probe_dragging = color
            self._multimeter_drag_cursor = (x, y)
            return True
        if not point_on_meter(layout, x, y):
            return False
        self.controller.select_measurement_tool(self.controller.MULTIMETER_TOOL_ID)
        if point_on_dial(layout, x, y):
            mode = mode_at_point(layout, x, y)
            if mode is None:
                self.controller.cycle_multimeter_mode()
            else:
                self.controller.set_multimeter_mode(mode)
        return True

    def _pick_up_desk_object(self, x, y):
        object_bounds = self._desk_object_bounds()
        if self._inside(object_bounds["trace"], x, y):
            self.controller.select_trace_tool()
            return True
        if self._inside(object_bounds["current_clamp"], x, y):
            self.controller.select_measurement_tool(self.controller.CURRENT_CLAMP_TOOL_ID)
            self._current_clamp_dragging = True
            self._current_clamp_cursor = (x, y)
            return True
        return False

    def _pick_up_board_clamp(self, x, y):
        if not self._clamp_on_board_at(x, y):
            return False
        self.controller.clear_measurement_position()
        self._current_clamp_dragging = True
        self._current_clamp_cursor = (x, y)
        return True

    def _clamp_on_board_at(self, x, y):
        position = self.controller.measurement_position
        if position is None or self.controller.measurement_tool_selected != self.controller.CURRENT_CLAMP_TOOL_ID:
            return False
        center = (
            self._grid_origin[0] + (position[0] + 0.5) * self._cell_size,
            self._grid_origin[1] + (position[1] + 0.5) * self._cell_size,
        )
        return (x - center[0]) ** 2 + (y - center[1]) ** 2 <= (self._cell_size * 0.9) ** 2

    def _remove_multimeter_probe_at(self, x, y):
        layout = self._multimeter_layout()
        red_tip, black_tip = self._multimeter_probe_tips(layout)
        color = probe_lead_at(layout, x, y, red_tip, black_tip)
        if color is None:
            return False
        self.controller.set_multimeter_probe(color, None)
        return True

    def _remove_current_clamp_at(self, x, y):
        if not self._clamp_on_board_at(x, y):
            return False
        self.controller.clear_measurement_position()
        self.controller.status_message = "Клещи возвращены на стол."
        return True

    def _drop_current_clamp(self, x, y):
        self._current_clamp_dragging = False
        self._current_clamp_cursor = None
        cell = self._screen_to_cell(x, y)
        if cell is None:
            self.controller.clear_measurement_position()
            return
        self.controller.position_measurement_probe(*cell)

    @staticmethod
    def _inside(bounds, x, y):
        return bounds[0] <= x <= bounds[0] + bounds[2] and bounds[1] <= y <= bounds[1] + bounds[3]

    def _drop_multimeter_probe(self, x, y):
        color = self._multimeter_probe_dragging
        if color is None:
            return
        self._multimeter_probe_dragging = None
        self._multimeter_drag_cursor = None
        location = probe_location_at(
            x,
            y,
            self._screen_to_cell(x, y),
            self.controller.project.board.active_layer,
            self._multimeter_socket_bounds(),
        )
        self.controller.set_multimeter_probe(color, location)

    def _handle_multimeter_scroll(self, x, y, scroll_y):
        layout = self._multimeter_layout()
        if scroll_y == 0 or not point_on_dial(layout, x, y):
            return False
        self.controller.select_measurement_tool(self.controller.MULTIMETER_TOOL_ID)
        direction = 1 if scroll_y > 0 else -1
        self.controller.cycle_multimeter_mode(direction)
        return True

    def _advance_multimeter_animation(self, delta_time):
        target = selector_angle_for_mode(self.controller.multimeter.mode)
        difference = (target - self._multimeter_selector_angle + 180.0) % 360.0 - 180.0
        progress = min(1.0, delta_time * 12.0)
        self._multimeter_selector_angle = (self._multimeter_selector_angle + difference * progress) % 360.0
